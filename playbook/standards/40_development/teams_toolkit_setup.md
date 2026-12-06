# Microsoft 365 Agents Toolkit（旧 Teams Toolkit）導入・設定手順

VS Code の Microsoft 365 Agents Toolkit（旧 Teams Toolkit）を使って、Bot プロジェクトの作成から Teams アプリのパッケージ作成・配布までを行う手順。


## 全体の流れ

1. VS Code に拡張機能をインストール
2. M365 開発者アカウントでサインイン
3. 新しい Bot プロジェクトを作成
4. 手動で作った JSON（Bot 情報）を移行
5. アプリのパッケージ（zip）を作り、Teams に入れる（または組織へ申請する）

---

## 1. VS Code に拡張機能をインストールする

1. VS Code を開き、左メニューの **［拡張機能］** アイコンをクリックする。
2. 検索窓に **「Microsoft 365 Agents Toolkit」** と入力する（旧名は「Teams Toolkit」。旧名で見つかるかは未確認）。
3. Microsoft 公式のものが表示されるので、**［インストール］** をクリックする。

## 2. M365 開発者アカウントでサインインする

1. インストール後、左メニューに Toolkit のアイコンが表示されるのでクリックする。
2. **「ACCOUNTS」** エリアの **［Sign in to Microsoft 365］** をクリックし、**カスタムアプリのアップロード権限**を持つアカウントでサインインする。権限の有無は、ACCOUNTS に「Custom App Upload Enabled / Disabled」と表示される。
   - 権限は、管理者が、Teams 管理センターの［Teams apps］→［Setup Policies］→［Global］で **［Upload custom apps］** をオンにして与える。反映には、最大 24 時間かかる。
3. （Azure を使う場合のみ）同様に **［Sign in to Azure］** も行う。

## 3. 新しい Bot プロジェクトを作成する

> 手動の JSON を直接読み込ませるよりも、一度 Toolkit のテンプレートからプロジェクトを出力し、そこに手動で作った設定を移植するのが確実。

1. Toolkit のメニューから **［Create New Agent/App］** を選ぶ。
2. **［Teams Agents and Apps］** → **［Other Teams Capabilities］** → **［Bot］** の順に選ぶ（版によって、階層やラベルが違う）。
3. 開発言語（JavaScript / TypeScript / Python など）を選ぶ。
4. 保存先フォルダとプロジェクト名を指定すると、必要なファイル群（正しい構造の `manifest.json` を含む）が自動生成される。

## 4. 手動で作った JSON（Bot 情報）を移行する

自動生成されたフォルダ内の **`appPackage`** フォルダに `manifest.json` が入っている。

1. 生成された `manifest.json` を開く。
2. 手動で作っていた古い JSON の値を、次のように移す。
   - トップレベルの `"id"`（テンプレートでは `"${{TEAMS_APP_ID}}"`）: 前回 Teams に入れたときと同じ **アプリ ID**
   - `bots[0].botId`（テンプレートでは `"${{BOT_ID}}"`）: 取得済みの **Bot ID**
   - プレースホルダを直接書き換えるより、`env/.env.<環境名>` の `TEAMS_APP_ID` と `BOT_ID` に、既存の値を入れるほうが、Toolkit の流儀に合う（推奨。この点は、公式 docs では確認していない）。
3. `"version"` を、前回より高い値（例：`1.0.1`）にする（semver で書く）。

## 5. パッケージを作り、Teams に入れる

どちらの場合も、先に、**LIFECYCLE** の **［Provision］** を実行する（アプリの登録や Azure の資源の作成を行う）。パッケージを作るには、Provision が済んでいる必要がある。

**自分やチームで試す場合（サイドロード）**

1. **UTILITY** の **［Zip Teams App Package］** で、`appPackage/build/` に zip を作る。
2. Teams の［アプリ］→［アプリを管理］→［アプリをアップロード］→［カスタム アプリをアップロード］で、zip を入れる。

**組織に配る場合**

1. **LIFECYCLE** の **［Publish］**（版により「Publish to Organization」）を実行する。zip の作成、検証、Developer Portal のアプリの更新を行ったうえで、**Teams 管理センターへ申請**される。
2. **管理者が承認**（［Manage apps］で、申請中のアプリを公開に変更）すると、組織のカタログに出る。申請しただけでは、組織には配られない。

---

## ポイント

- テンプレートから生成した `manifest.json` をベースに、手動 JSON の `id` と `botId` だけを移すのが安全。
- manifest を変えたら、`version` を上げる（スキーマの要件）。同じ版のままだと反映されないことがある、という挙動は、公式では確認できていない。
- アップロードには、「カスタムアプリのアップロード権限」を持つ M365 アカウントが必要。組織への Publish には、さらに管理者の承認が要る。
- ラベル（メニュー名、ボタン名）は、拡張機能の版で変わる。迷ったら、公式の docs（Microsoft Learn の Agents Toolkit のページ）と、実際の画面を見る。
