# 晴れる屋 福箱2027 → Discord 通知bot

晴れる屋の福箱2027（https://www.hareruyamtg.com/ja/products/search?tags=791 ）を15分おきに確かめ、
新しい商品が載ったら Discord に商品名・価格・在庫・商品ページを投稿します。
一度通知した商品は state/notified.json に記録され、同じものは二度通知しません。

## 必要なファイル（2つだけ）
- check.py
- .github/workflows/fukubako.yml

## 設定手順
リポジトリとファイル（このリポジトリの check.py と .github/workflows/fukubako.yml）はもう置いてあります。残りは次の3つです。

1. Discord で通知したいチャンネルの「チャンネルの編集」→「連携サービス」→「ウェブフック」→「新しいウェブフック」→「ウェブフックURLをコピー」。
   この URL は知っている人なら誰でも投稿できる鍵なので、チャットやファイルには貼らないでください。
2. GitHub のリポジトリで「Settings」→「Secrets and variables」→「Actions」→「New repository secret」。
   Name に DISCORD_WEBHOOK_URL、Secret にコピーした URL を貼って保存。
3. 「Actions」タブ →「晴れる屋 福箱ウォッチ」→「Run workflow」→ mode を test のまま実行。
   Discord に「テスト通知です」と届けば設定完了。あとは15分おきに自動で動きます。

## 知っておくこと
- Secret を入れる前に自動実行が来ると、その回は失敗になり GitHub からメールが届くことがあります。
- 公開リポジトリなので Actions は無料で使い放題です。Secret（Webhook URL）は外からは見えません。
- GitHub の定期実行は混み具合で数分〜十数分遅れることがあります。
- 晴れる屋の検索が失敗した時や、サイトの仕組みが変わって絞り込みが効かない時は通知せず、その回の実行が失敗（赤い×）になります。GitHub から失敗のメールが届くことがあります。
- 止め方: 「Actions」→「晴れる屋 福箱ウォッチ」→ 右上の「…」→「Disable workflow」。福箱が出て買い終わったら、または1月上旬に止めてください。
- 福箱の通知は追加分も届きます（新しい種類が追加されたらその分だけ）。
