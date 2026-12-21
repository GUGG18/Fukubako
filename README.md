# 晴れる屋 福箱2027 → Discord 通知bot

晴れる屋の福箱2027（https://www.hareruyamtg.com/ja/products/search?tags=791 ）を15分おきに確かめ、
新しい商品が載ったら、Discord に招待した bot が商品名・価格・在庫・商品ページを投稿します。
一度通知した商品は state/notified.json に記録され、同じものは二度通知しません。新しく追加された分は届きます。

動かしているのは GitHub Actions なので、bot は「通知を送るだけ」です。
「/check」のようなコマンドには答えません（常に動いているサーバーが無いため）。
メンバー一覧では bot がオフライン表示のままですが、投稿はできます。

## ファイル
- check.py（Python 標準ライブラリのみ）
- .github/workflows/fukubako.yml（15分おきの自動実行と、手動のテスト実行）

## 設定手順

トークンは bot になりすませる鍵です。チャットやファイルには貼らず、GitHub の Secret にだけ入れてください。

1. **bot を作る:** https://discord.com/developers/applications を開き、「New Application」で名前（例: 福箱ウォッチ）を付けて作成。
2. **トークンをコピー:** 左の「Bot」→「Reset Token」→ 表示されたトークンをコピー（一度しか表示されません）。
3. **招待URLを作る:** 左の「OAuth2」→「OAuth2 URL Generator」。
   - SCOPES で bot にチェック
   - BOT PERMISSIONS で View Channels と Send Messages の2つだけにチェック
   - 一番下の Generated URL を開き、通知したいサーバーを選んで「認証」
4. **チャンネルIDをコピー:** Discord の「ユーザー設定」→「詳細設定」→「開発者モード」をオン。
   通知したいチャンネルを長押し（PCは右クリック）→「チャンネルIDをコピー」。
   非公開チャンネルなら、そのチャンネルの権限で bot（または bot のロール）にも見る・送るを許可してください。
5. **GitHub に Secret を2つ入れる:** リポジトリの「Settings」→「Secrets and variables」→「Actions」→「New repository secret」。
   - DISCORD_BOT_TOKEN ＝ 2 のトークン
   - DISCORD_CHANNEL_ID ＝ 4 のチャンネルID（複数のチャンネルに送るならカンマ区切り。例: 111111,222222）
6. **テスト:** 「Actions」→「晴れる屋 福箱ウォッチ」→「Run workflow」を mode test のまま実行。
   チャンネルに「テスト通知です」と届けば完了です。あとは15分おきに自動で動きます。

## うまくいかない時
Actions の実行結果（赤い×）を開くと、原因が日本語で出ます。
- 401: トークンが違う → DISCORD_BOT_TOKEN を入れ直す
- 403: bot がそのチャンネルに投稿できない → 招待できているか、チャンネルの権限を確認
- 404: チャンネルIDが違う → サーバーIDではなくチャンネルIDを入れる

## 知っておくこと
- GitHub の定期実行は混み具合で数分〜十数分遅れることがあります。
- Secret を入れる前に自動実行が来ると、その回は失敗になり GitHub からメールが届くことがあります。
- 晴れる屋の検索が失敗した時や、サイトの仕組みが変わって絞り込みが効かない時は通知せず、その回は失敗になります。
- 止め方: 「Actions」→「晴れる屋 福箱ウォッチ」→ 右上の「…」→「Disable workflow」。福箱を買い終えたら、または1月上旬に止めてください。
- トークンが漏れたかもしれない時は、Developer Portal の「Reset Token」で作り直し、Secret を入れ替えてください。
