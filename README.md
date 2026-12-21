# 晴れる屋 福箱2027 → Discord 通知bot

晴れる屋の福箱2027（https://www.hareruyamtg.com/ja/products/search?tags=791 ）を15分おきに確かめ、
新しい商品が載ったら Discord に商品名・価格・在庫・商品ページを投稿します。
一度通知した商品は state/notified.json に記録され、同じものは二度通知しません。

## 必要なファイル（2つだけ）
- check.py
- .github/workflows/fukubako.yml

## 設定手順
1. GitHub のアカウントを作る（github.com）。
2. 右上の「+」→「New repository」。名前は例えば fukubako-watch。
   - Public: Actions の実行時間は無制限。Secret（Webhook URL）は公開されません。見えるのはコードと通知済みの記録だけ。
   - Private: 無料枠は月2000分。15分おきだと1日約96分使うので、約3週間で使い切ります。Private にするなら yml の "*/15" を "*/30" にしてください。
3. リポジトリで「Add file」→「Create new file」。
   - 名前に check.py と入れ、check.py の中身を貼って「Commit changes」。
   - もう一度「Create new file」で、名前に .github/workflows/fukubako.yml と入れ（/ を打つとフォルダになります）、yml の中身を貼って「Commit changes」。
4. Discord で通知したいチャンネルの「チャンネルの編集」→「連携サービス」→「ウェブフック」→「新しいウェブフック」→「ウェブフックURLをコピー」。
   この URL は知っている人なら誰でも投稿できる鍵なので、チャットやファイルには貼らないでください。
5. GitHub のリポジトリで「Settings」→「Secrets and variables」→「Actions」→「New repository secret」。
   Name に DISCORD_WEBHOOK_URL、Secret にコピーした URL を貼って保存。
6. 「Actions」タブ →「晴れる屋 福箱ウォッチ」→「Run workflow」→ mode を test のまま実行。
   Discord に「テスト通知です」と届けば設定完了。あとは15分おきに自動で動きます。

## 知っておくこと
- GitHub の定期実行は混み具合で数分〜十数分遅れることがあります。
- 晴れる屋の検索が失敗した時や、サイトの仕組みが変わって絞り込みが効かない時は通知せず、その回の実行が失敗（赤い×）になります。GitHub から失敗のメールが届くことがあります。
- 止め方: 「Actions」→「晴れる屋 福箱ウォッチ」→ 右上の「…」→「Disable workflow」。福箱が出て買い終わったら、または1月上旬に止めてください。
- 福箱の通知は追加分も届きます（新しい種類が追加されたらその分だけ）。
