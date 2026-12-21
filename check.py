"""晴れる屋「福箱2027」が出たら Discord に知らせる小さな bot。

GitHub Actions から 15 分おきに動かす前提。追加のライブラリは不要（Python 標準のみ）。

使い方:
  python check.py --mode check   # 通常: 新しく出た福箱だけ通知する
  python check.py --mode test    # テスト: 今の件数を Discord に 1 回送るだけ
  python check.py --mode check --dry-run   # Discord に送らず画面に出すだけ

環境変数:
  DISCORD_WEBHOOK_URL  Discord の Webhook URL（GitHub の Secret に入れる）
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

# 福箱2027 のタグ番号（商品一覧ページ https://www.hareruyamtg.com/ja/products/search?tags=791 と同じ）
TAG_ID = os.environ.get("FUKUBAKO_TAG_ID", "791")
LIST_PAGE_URL = f"https://www.hareruyamtg.com/ja/products/search?tags={TAG_ID}"
# 一覧ページが裏で使っている検索の窓口。fq.tag でタグを絞り込める
API_URL = "https://www.hareruyamtg.com/ja/products/search/unisearch_api"
DETAIL_URL = "https://www.hareruyamtg.com/ja/products/detail/{product}?lang=JP"

# 個人情報を含まない汎用の名前
USER_AGENT = "Mozilla/5.0 (compatible; fukubako-watch/1.0)"
DISCORD_USER_AGENT = "DiscordBot (fukubako-watch, 1.0)"

STATE_FILE = Path(__file__).resolve().parent / "state" / "notified.json"

# タグの絞り込みが効かなくなると全商品（30万件以上）が返るので、その時は通知しない
SANITY_MAX = 500


class FetchError(Exception):
    pass


def fetch_products(tag_id: str = TAG_ID, retries: int = 3) -> tuple[int, list[dict]]:
    """福箱タグの商品を (件数, 商品リスト) で返す。"""
    query = urllib.parse.urlencode(
        {"fq.tag": tag_id, "rows": 100, "page": 1}
    )
    url = f"{API_URL}?{query}"
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.load(resp)
            return parse_response(data)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, FetchError) as e:
            last_err = e
            if attempt < retries - 1:
                time.sleep(10 * (attempt + 1))
    raise FetchError(f"晴れる屋の検索に失敗しました: {last_err}")


def parse_response(data: dict) -> tuple[int, list[dict]]:
    try:
        body = data["response"]
        num_found = int(body["numFound"])
        docs = body.get("docs") or []
    except (KeyError, TypeError, ValueError) as e:
        raise FetchError(f"返ってきたデータの形が想定と違います: {e}")
    if num_found > SANITY_MAX:
        raise FetchError(
            f"{num_found} 件返りました。タグの絞り込みが効いていない可能性があるので通知しません"
        )
    return num_found, docs


def load_state() -> set[str]:
    if STATE_FILE.exists():
        try:
            return set(json.loads(STATE_FILE.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, TypeError):
            return set()
    return set()


def save_state(ids: set[str]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(
        json.dumps(sorted(ids), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def doc_key(doc: dict) -> str:
    # 同じ商品IDで状態違いが並ぶことがあるので、ID と名前と値段で区別する
    return f"{doc.get('product')}|{doc.get('product_name')}|{doc.get('price')}"


def format_price(price) -> str:
    try:
        return f"¥{int(price):,}"
    except (TypeError, ValueError):
        return "価格不明"


def format_stock(stock) -> str:
    try:
        n = int(stock)
    except (TypeError, ValueError):
        return ""
    return f"在庫{n}" if n > 0 else "在庫なし"


def build_messages(new_docs: list[dict], total: int) -> list[str]:
    """Discord の 1 投稿 2000 文字の上限に合わせて分けて返す。"""
    header = f"🎁 晴れる屋の福箱2027が出ました（新しく{len(new_docs)}件、全部で{total}件）\n{LIST_PAGE_URL}\n"
    lines = []
    for d in new_docs:
        name = d.get("product_name") or "名前不明"
        stock = format_stock(d.get("stock"))
        url = DETAIL_URL.format(product=d.get("product"))
        lines.append(f"・{name} {format_price(d.get('price'))} {stock}\n  <{url}>")
    messages, current = [], header
    for line in lines:
        if len(current) + len(line) + 1 > 1900:
            messages.append(current)
            current = ""
        current += line + "\n"
    if current:
        messages.append(current)
    return messages


def send_discord(content: str, webhook_url: str | None, dry_run: bool) -> None:
    if dry_run or not webhook_url:
        print("---- Discord に送る内容（送信はしていません）----")
        print(content)
        return
    payload = json.dumps({"content": content}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": DISCORD_USER_AGENT},
        method="POST",
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20):
                return
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(5)
                continue
            raise


def run(mode: str, dry_run: bool, fetch=fetch_products) -> int:
    webhook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip() or None
    if not webhook and not dry_run:
        print("DISCORD_WEBHOOK_URL が設定されていません。GitHub の Secret を確かめてください。")
        return 1

    total, docs = fetch()
    print(f"福箱2027: {total} 件")

    if mode == "test":
        send_discord(
            f"✅ テスト通知です。晴れる屋の福箱2027は今 {total} 件載っています。\n{LIST_PAGE_URL}",
            webhook,
            dry_run,
        )
        return 0

    notified = load_state()
    new_docs = [d for d in docs if doc_key(d) not in notified]
    if not new_docs:
        print("新しい福箱はありません。")
        return 0

    for msg in build_messages(new_docs, total):
        send_discord(msg, webhook, dry_run)
    if not dry_run:
        save_state(notified | {doc_key(d) for d in new_docs})
    print(f"{len(new_docs)} 件を通知しました。")
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["check", "test"], default="check")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    try:
        return run(args.mode, args.dry_run)
    except FetchError as e:
        print(e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
