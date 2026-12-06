# 9 Claude Code Plugins Every Developer Should Install in 2026

> 原本：同じフォルダの `1017_9-plugins_verify.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 出典: Medium / Mohit Vaswani, 2026年8月（本文に「6 days ago」「8 min read」の表記あり）
- URL: 不明（ローカルの変換ファイルに URL の記載がない。Medium の記事タイトルと著者名のみ判明）
- 原文ファイル: 削除済み（2026-10-17。要約は本ノートの1章）（PDF 15ページの機械変換。体裁崩れあり）
- 検証日: 2026-10-17（リポジトリの状態・star 数はこの時点のもの）

---

## 1. 要約

### 前提となる主張

- 「Anthropic が **5月に**プラグインマーケットプレイスを出した」ことで Claude Code の形が一変した。
- 「公式マーケットプレイスは **200 を超え**、大半はノイズ」。著者が選んだ 9 本だけが価値があるとする。
- 導入は約10秒。`/plugin` を開き Discover タブで探す。**公式マーケットプレイスは初回起動時に既定で読み込まれる**。他所のものは `/plugin marketplace add <owner>/<repo>` のあと `/plugin install <name>` を実行する。
- FAQ: プラグインは無料。インストールは「グローバルが既定」で `~/.claude/plugins/` に置かれ、全プロジェクトで有効。
- 全部入れる必要はなく、最初は security-guidance と code-review、次に Context7（進みの速いフレームワーク）と claude-mem（長期プロジェクト）を勧める。
- 記事中に著者自作の「AgentsKit」（エージェント／スキル／プラグインのライブラリ）の宣伝が入っている。9 本の選定に利害関係はないが、記事は宣伝を兼ねる。

### 紹介された9プラグイン

| # | プラグイン | 提供元（記事の記載） | 主張されている効能 | 記事のインストール表記 | 数値 |
| --- | --- | --- | --- | --- | --- |
| 1 | security-guidance | Anthropic | Claude が**ファイルを編集する直前に**変更を読み、コマンドインジェクション・ハードコードされた秘密・安全でない入力処理を警告する | `/plugin install security-guidance` | なし |
| 2 | code-review | Anthropic | 上級開発者のようにロジック・エッジケース・命名を見る。**オンデマンド実行、または作業中に自動チェック**。重要なものだけ指摘する | `/plugin install code-review` | なし |
| 3 | Context7 | 記載なし | 最新・バージョン一致のドキュメントを Claude の文脈に流し込み、存在しない API の幻覚を減らす | `/plugin install context7` | なし |
| 4 | Superpowers | 記載なし | TDD・体系的デバッグ・ブレインストーミング・相互レビューするサブエージェント等の規律をスキルとして与える | マーケットプレイス追加後 `/plugin install superpowers` | なし |
| 5 | Chrome DevTools MCP | 記載なし | ネットワーク・コンソール・DOM を検査。**既存のログイン済み Chrome セッション**で実ページをデバッグ | `/plugin install chrome-devtools-mcp` | なし |
| 6 | Anthropic Language Servers（LSP pack） | Anthropic | 十数言語の LSP（型情報・定義ジャンプ・診断）を Claude に与える | 言語ごとに `/plugin install`（TypeScript が最初の一歩） | 「十数言語」 |
| 7 | claude-mem | 記載なし | セッション内容を取り込み・圧縮し、次回に関連部分を戻す | マーケットプレイス追加後 `/plugin install claude-mem` | GitHub star「21,000 超」 |
| 8 | Frontend Design | Anthropic | 「灰色の Bootstrap 風」の既定を避け、レイアウト・階層・デザインの意図を強める | `/plugin install frontend-design` | なし |
| 9 | skill-creator | 記載なし | 自分のワークフローをスキル／プラグイン化する支援 | `/plugin install skill-creator` | なし |

効能の記述は全て著者の体験談で、ベンチマーク・測定値はない。数値は「200超」「21,000 star」「十数言語」のみ。

### 読者コメント（2件）

- 称賛の一言。
- 「有用なのはコマンドを増やすものではなく、文脈（ライブドキュメント・コード知能・記憶・ブラウザ）を改善するもの」。

---

## 2. 検証結果

GitHub API（`api.github.com/repos/...`）、`raw.githubusercontent.com` の README／plugin.json／marketplace.json／hooks.json、公式ドキュメント（code.claude.com）、Claude Code の CHANGELOG、npm レジストリ、Anthropic のお知らせ記事を閲覧して確認した。プラグインのインストールや実行はしていない（取得と閲覧のみ）。

### 2.1 事実確認（○＝裏が取れた／△＝部分的／×＝食い違い）

| 検証項目 | 結果 | 根拠 |
| --- | --- | --- |
| 公式マーケットプレイスが初回起動時に既定で追加される | ○ | 公式ドキュメント「Install a plugin」「Anthropic's marketplaces」。対話的な端末セッションの初回起動時に追加。管理ポリシーや環境変数 `CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL` で止められる |
| 公式マーケットプレイスの規模「200 超」 | ○（むしろ控えめ） | `anthropics/claude-plugins-official` の `.claude-plugin/marketplace.json` に **315 件**（2026-10-17 時点）。「大半がノイズ」は著者の評価で検証不能 |
| `/plugin marketplace add <owner>/<repo>` の書式 | ○ | 公式ドキュメント「Add a marketplace」。GitHub の `owner/repo`、`#ref` でタグ固定、git URL、ローカルパス等が使える |
| プラグインの無料性 | △ | プラグイン自体の配布は無料。ただし後述のとおり security-guidance は API／サブスク枠を追加消費し、claude-mem は有料の外部サービスとの連携を前面に出す |
| 全プロジェクトで有効（ユーザースコープ） | △ | ドキュメントは user／project／local の3スコープ。シェルからの `claude plugin install` は user が既定。セッション内の `/plugin install` は詳細画面を開いてスコープを選ばせる。「`~/.claude/plugins/` に置かれる」はデータ領域 `~/.claude/plugins/data/<id>/` の記載のみ確認。有効化の記録先は `~/.claude/settings.json` の `enabledPlugins` |
| security-guidance の実在・提供元 | ○ | 公式マーケットに v2.0.14、作者 Anthropic（`plugin.json` の author は Anthropic 社員）。ライセンスは `LICENSE` ファイルあり（API 上は license 判定なし） |
| code-review の実在・提供元 | ○ | 公式マーケットに登録。`plugins/code-review/`、作者 Anthropic |
| Context7 が公式マーケットにある | ○（注記あり） | `external_plugins/context7`、タグ `community-managed`。**提供元は Upstash**で Anthropic ではない |
| Superpowers が公式マーケットにある | ○ | marketplace.json に `obra/superpowers.git` を sha 固定で登録。README も `/plugin install superpowers@claude-plugins-official` を第一に案内 |
| Chrome DevTools MCP が公式マーケットにある | ○ | `ChromeDevTools/chrome-devtools-mcp` を sha 固定で登録。プラグイン名は `chrome-devtools-mcp`（記事と一致） |
| LSP プラグインが十数言語 | ○（ただし形が違う） | 公式ドキュメントと marketplace.json に **13 本**（12 本が Anthropic 製、`liquid-lsp` のみ Shopify 製）。1つの「パック」ではなく言語ごとの独立プラグイン |
| frontend-design の実在・提供元 | ○ | 公式マーケットに登録。作者 Anthropic。`anthropics/claude-code` の demo マーケットにも同名で存在 |
| skill-creator の実在・提供元 | ○ | 公式マーケットに登録。作者 Anthropic。SKILL.md は約 33KB で、評価・ベンチマーク用スクリプト群を同梱 |
| claude-mem の実在・ライセンス | ○ | `thedotmack/claude-mem`、Apache-2.0、v13.41.0、最終 push 2026-10-17 |
| claude-mem のインストール手順（マーケット追加→install） | ○ | README に `/plugin marketplace add thedotmack/claude-mem` → `/plugin install claude-mem`。公式マーケットには**無い**（`mem` を含む名前は無関係の `remember` のみ） |
| Superpowers の機能説明（TDD・デバッグ・サブエージェント） | ○ | README と `skills/` に test-driven-development、systematic-debugging、subagent-driven-development（仕様適合→コード品質の2段階レビュー）、brainstorming、writing-plans、verification-before-completion 等 15 スキル |
| Context7 の機能説明 | ○ | README に `resolve-library-id` と `query-docs`、バージョン指定可。ホスト型リモート MCP（`https://mcp.context7.com/mcp`）に接続 |
| Chrome DevTools MCP の機能説明 | ○ | README に performance trace、network、console（ソースマップ付きスタック）、Puppeteer による自動操作 |
| frontend-design の「AI生成UIの画一化を避ける」 | ○（具体像が違う） | SKILL.md が避けるべき既定として挙げるのは「クリーム背景＋セリフ見出し＋テラコッタ」「SaaS カード群」等。記事の「灰色の Bootstrap 風」ではない |

#### GitHub の規模（2026-10-17 時点、GitHub API）

| リポジトリ | star | 最終 push | ライセンス |
| --- | --- | --- | --- |
| anthropics/claude-plugins-official | 41,008 | 2026-10-17 | Apache-2.0 |
| anthropics/claude-code | 151,310 | 2026-10-16 | 判定なし |
| anthropics/skills | 181,659 | 2026-10-09 | 判定なし |
| upstash/context7 | 63,179 | 2026-10-17 | MIT |
| obra/superpowers | 300,891 | 2026-10-10 | MIT |
| ChromeDevTools/chrome-devtools-mcp | 53,698 | 2026-10-16 | Apache-2.0 |
| thedotmack/claude-mem | 101,279 | 2026-10-17 | Apache-2.0 |

いずれも活発に更新され、アーカイブ済みのものはない。

### 2.2 誤り・誇張・注意点

**① 「5月にプラグインマーケットプレイスが出た」は裏が取れない（事実と食い違う）**

- Claude Code の CHANGELOG では、プラグイン機構（`/plugin install`、`/plugin marketplace`）は **v2.0.12 で公開**。Anthropic のお知らせ記事「Customize Claude Code with plugins」の日付は **2025年10月9日**（public beta）。
- 公式マーケットプレイスのリポジトリ `claude-plugins-official` の作成日は 2025-11-20。
- 「2026年5月」に何らかの出来事があったかどうかは、確認した範囲では見つからなかった。記事の時期の記述は鵜呑みにしない。

**② 「公式マーケットプレイス」の範囲が曖昧：記事の 9 本のうち claude-mem は公式ではない**

- 公式・コミュニティ・デモの3種類があり、名前は `claude-plugins-official`／`claude-community`／`claude-code-plugins`（公式ドキュメント）。
- 記事は「公式マーケットが 200 超」と書いたうえで 9 本を並べるが、**claude-mem は公式マーケットに無い**（個人マーケット `thedotmack`）。Context7 と Superpowers も Anthropic 製ではなく、公式マーケットが取り込んだ外部／コミュニティ管理のプラグイン。「Anthropic が選んだ」という印象で読むと誤る。
- Superpowers は記事では「マーケットを追加してから」とあるが、現在は公式マーケットで `superpowers@claude-plugins-official` として直接入る。追加手順は不要（記事の方が古い）。

**③ インストールコマンドの書式が現行ドキュメントと違う**

- 公式ドキュメントの書式は `/plugin install <plugin>@<marketplace>`（例 `commit-commands@claude-plugins-official`）。記事は `@marketplace` を付けない。
- 公式ドキュメントでは、セッション内の `/plugin install` はその場でインストールせず、**詳細画面を開いてレビューとスコープ選択を促す**挙動。記事の「10秒、これで終わり」とは使用感が違う。
- `@marketplace` を省いた書式がそのまま通るかは、ドキュメントの範囲では確認できなかった（取れなかった）。デモマーケット `anthropics/claude-code` を追加した古い手順も存在し、同名プラグインが両方にあるため、公式ドキュメントは公式側からの導入を勧めている。

**④ security-guidance：「編集の直前に読む」は不正確。実体は3層で、LLM 呼び出しとファイル内容の送信を伴う**

- hooks.json では `PostToolUse`（`Edit|Write|MultiEdit|NotebookEdit`）が**編集後**に走る正規表現警告（約25パターン）。`PreToolUse` は定義されていない。「着地する前に読む」ではない。
- 追加で (a) 各ターン終了時（`Stop`）に差分を LLM（既定は最新の Opus）へ送る diff レビュー、(b) `git commit`／`git push` 時に SDK 駆動のエージェント型レビュアーがコードを `Read`／`Grep`／`Glob` で辿る、の2層がある。いずれも既定で有効。
- 記事は「無料」「軽い」印象だが、**README 自身が API 経路（サブスク枠）の追加消費を明記**。ログ例は 1 回のレビューで in=31,994／out=3,250 トークン、推定 0.193 ドル（あくまで README の記載例で、自分の環境での測定ではない）。`SG_DUAL_OR=on` で約 2 倍。
- 送信内容: 変更ファイルのパス・差分・関連ファイル内容。エージェント型は追加で辿ったファイルも送る（既定では `api.anthropic.com`、ゲートウェイ設定ならそちら）。
- 記事の「API キーの貼り付けを検出した」という体験談は、パターン層の「hardcoded secrets」と整合するが、再現はしていない。

**⑤ code-review：「作業中に自動チェック」「手元の変更をレビュー」は当てはまらない**

- 実体は `commands/code-review.md` のスラッシュコマンド `/code-review` 1つ。**GitHub のプルリクエストを対象**とし、`gh pr view`／`gh pr diff`／`gh pr comment` 等を許可して、最終的に **PR へコメントを投稿**する。hooks は無く、自動実行の仕組みは確認できなかった。
- 複数の並列エージェント（README は4、コマンド本文は5と記載が食い違う）が CLAUDE.md 準拠・バグ・git blame・過去 PR のコメント・コード内コメントの観点で見て、信頼度 80 未満を捨てる。「ロジック・命名の細かい指摘」より「大きなバグ中心、細かい指摘は避ける」設計。
- 記事の「命名を見る」「チェックしながら進む」はコマンド本文の指示と合わない。PR を作らない個人作業では使いにくい。投稿先が PR コメントである点も記事は触れていない。

**⑥ Chrome DevTools MCP：「既存のログイン済み Chrome セッションを使う」は既定動作ではない**

- 公式マーケット経由の `.mcp.json` は `npx chrome-devtools-mcp@1.11.0` を起動するだけ。設定ドキュメントでは、既定のユーザーデータディレクトリは `$HOME/.cache/chrome-devtools-mcp/chrome-profile`（専用プロファイル、既定で永続）。**普段使いの Chrome のログイン状態は既定では引き継がない**。既存のブラウザへ繋ぐには `--autoConnect`／`--browserUrl` 等の追加設定が要る。
- README の免責: ブラウザ内の内容（データ全般）が MCP クライアントに公開され、検査・変更が可能。**Google が使用統計を既定で収集**（`--no-usage-statistics` で停止）。パフォーマンス系ツールは **トレース URL を Google CrUX API に送ることがある**（`--no-performance-crux` で停止）。npm レジストリへの更新確認も既定で行う。記事は一切触れていない。
- 「ログイン済みセッションに繋ぐ」使い方を選ぶと、認証済みの内部サイトや個人情報を AI に見せることになる。後述の運用で避ける。

**⑦ LSP は「パック」ではなく、言語サーバー本体を別途インストールする前提**

- 公式ドキュメント: プラグインは「どのコマンドで言語サーバーを起動するか」を定義するだけで、**言語サーバー本体を含まない**。TypeScript なら `npm install -g typescript-language-server typescript` が先に必要。記事は欠落。
- 端末セッションでのみ動作し、クラウドセッションでは言語サーバーが起動しない。
- 「診断や型情報で幻覚が減る」は、公式ドキュメントの「編集後に型エラーを検知する」趣旨と整合するが、減少量の測定値はどこにもない。

**⑧ claude-mem：「21,000 star 超」は古い数字。それより、導入物と外部サービスが重い**

- 現在の star は 101,279。記事の数字は少なくとも現在とは大きく違う（記事執筆時点の数字かどうかは確認できなかった）。
- hooks は `Setup`・`SessionStart`・`UserPromptSubmit`・`PreToolUse`（`Read|Bash|Grep|Glob` 等）・`PostToolUse`（matcher `*`）・`Stop`・`PostToolUseFailure`・`SessionEnd` の **8種**。**全ツール使用を観測として記録**する。
- 本体は常駐の **Worker サービス（Bun 管理の HTTP API）＋SQLite＋Chroma ベクトル DB**。要件は Node 20 以上、Bun と uv（無ければ自動導入）。設定は `~/.claude-mem/settings.json`。
- `SessionStart` の `ensure-launcher.cjs` は、Bun で**ランチャーを `bun build --compile` して `~/.local/bin/claude-mem` に置き、シェルの rc ファイル（zsh なら `~/.zshrc`）に PATH 追記を行う**コードを含む（閲覧のみ。実行はしていない）。プラグインの導入が「`/plugin install` だけ」で済まない。
- README が最初に案内するのは `npx claude-mem install` で、**ブラウザでのサインイン（メールのマジックリンク）、30日間の無料トライアル、クラウド同期（cmem.ai）**への導線がある。記憶の要約処理に使うプロバイダは、同社の observer／OpenRouter や Gemini の自前キー／Anthropic のプランから選ぶ。サインインしない場合は `--provider` 指定または `CLAUDE_MEM_ONLINE_OPTIN=false`。どのプロバイダでも、**ツール出力の内容が外部の要約モデルに渡る経路がある**と読める（実際の送信内容は未確認）。
- README の末尾に、第三者が作成した暗号資産トークン「CMEM」を作者が公認している旨の記載がある。記事の「無料」の前提と合わない。商用との接点が最も強いプラグインである。
- 記事の「前日の判断を覚えている」という効能は、仕組み（セッション圧縮→次回注入）と整合する。ただし毎回の注入分のトークン消費や、誤った記憶が混入する失敗モードの測定値は見つからなかった。

**⑨ Superpowers：「スキルを使えるようにする」ではなく、全セッションの冒頭に強い指示を注入する**

- `SessionStart`（`startup|clear|compact`）フックが `using-superpowers` スキル全文（約 3.2KB）を `<EXTREMELY_IMPORTANT>` で包んでコンテキストに注入する。内容は「1% でも該当し得るならスキルを必ず呼べ」という強制調。つまり**毎セッション、軽い質問でもスキル呼び出しを促す**設計。
- README の説明: 要件確認→設計の分割提示→実装計画→サブエージェント駆動の実装。「数時間自律で動くこともある」とある。小さな修正には過剰になりやすく、トークンと時間のコストが上がる方向。測定値は見つからなかった。
- README に**テレメトリの注記**: brainstorming の任意機能「visual companion」のロゴ読み込みで Superpowers のバージョンが送信される（無効化は `SUPERPOWERS_DISABLE_TELEMETRY` 等。Claude Code の `DISABLE_TELEMETRY` も尊重）。プロジェクト情報は含まないと明記。
- 記事の「マーケット追加が要る」は古い（②）。

**⑩ Context7：クエリはホスト型の外部サーバーに送られる。「Anthropic 製」ではない**

- 公式マーケット版は `type: http` の MCP で `https://mcp.context7.com/mcp?client=claude-code-plugin` に接続。ライブラリ名と質問文が **Context7（Upstash）のサーバー**に送られる。API キー無しの匿名利用は共有レート制限。サーバー側（API バックエンド・解析・クロール）は非公開（リポジトリの README に明記）。
- マニフェストの説明に「Authenticate with Context7 when prompted」とあり、README／marketplace.json の「Works anonymously」と文言が食い違う（実際の挙動は未確認）。
- 「幻覚がほぼ消える」は著者の体感で、測定値は無い。取得したドキュメントがそのまま文脈に入るため、質問のたびにトークンが増える。

**⑪ frontend-design の効果の根拠は薄く、これは「スキル」である**

- 実体は SKILL.md 1 本（約 9.4KB）で、自動発動を想定（README「Claude automatically uses this skill for frontend work」）。作者名・Cookbook への参照あり。
- 記事の「灰色の Bootstrap 風」は SKILL.md の記述と違う（上記）。Anthropic 自身の既定の配色（アクセント `#D97757` 付近）を「生成物の目印」として避けさせる記述がある。品質向上の定量根拠は無い。

**⑫ 記事全体に欠けている観点: セキュリティ、コスト、失敗モード**

- 9 本のうち、**hooks を持つ**のは security-guidance、Superpowers、claude-mem の少なくとも3本。**MCP サーバーを起動／接続する**のは Context7（リモート）、Chrome DevTools MCP（ローカル `npx`）、claude-mem（ローカル stdio）。公式ドキュメント自身が「プラグインは hooks と MCP サーバーを実行し得るので、導入前に画面を読め」と注意している。記事はこれに触れない。
- 同ドキュメントの詳細画面には、公式マーケットのプラグインについて「Context cost」（毎ターン追加分と呼び出し時の追加分のトークン推定）が出るとある。**導入前にこの数値を見る**のが、記事に欠けた最大の実務手順。
- 「全部入れず、必要になってから」という著者の助言は妥当。ただし根拠が「遅く散らかる」という感覚のみで、トークンや待ち時間の具体的な負担は示していない。

### 2.3 各プラグインのセキュリティ・コスト整理

| プラグイン | hooks | MCP／常駐 | ネットワーク送信 | 必要な権限・前提 | コスト・失敗モード（確認できたもの） |
| --- | --- | --- | --- | --- | --- |
| security-guidance | あり：SessionStart／UserPromptSubmit／PostToolUse／Stop（Bash の commit・push 時も） | なし（Python フックが SDK を呼ぶ） | 差分・ファイル内容を LLM エンドポイントへ（既定 `api.anthropic.com`） | Claude Code 2.1.144 以上、Python 3.8 以上、API 経路。SessionStart で `~/.claude/security/agent-sdk-venv` に venv を作り **pip で Agent SDK を導入**（最大 180 秒の SessionStart フック） | レビュー1回の推定 0.19 ドル程度（README の例）。Opus が既定。venv／pip の失敗で縮退あり。誤検知。ログ `~/.claude/security/log.txt` |
| code-review | なし | なし | GitHub（`gh` 経由）。PR にコメントを書き込む | `gh` の認証、対象は PR | 並列4〜5エージェント分のトークン。PR が無いと使えない。コメント投稿という副作用がある |
| Context7 | なし | リモート MCP（HTTP） | ライブラリ名・質問を `mcp.context7.com` へ | 任意の `CONTEXT7_API_KEY` | 取得ドキュメント分のトークン、匿名のレート制限、外部障害時の欠落 |
| Superpowers | あり：SessionStart のみ | なし | 通常は無し。任意機能のロゴ読み込みでバージョン送信（無効化可） | 特になし | 毎セッション約 3.2KB の指示注入＋重いワークフロー。小タスクで過剰 |
| Chrome DevTools MCP | なし | ローカル MCP（`npx chrome-devtools-mcp@1.11.0`、Node と Chrome 必須） | 使用統計（Google、既定オン）、CrUX への URL 送信、npm 更新確認 | Chrome（公式対応は Chrome／Chrome for Testing のみ） | ブラウザ内容の全面公開。実行時に npm から取得。ログイン情報のあるプロファイルを渡すと危険 |
| LSP（言語別 13 本） | なし | 言語サーバーを起動（LSP） | 無し（言語サーバー次第） | 言語サーバー本体の事前導入 | 導入漏れで動かない。端末セッションのみ |
| claude-mem | あり：8 種（全ツール使用を観測） | 常駐 Worker＋MCP（stdio）。SQLite・Chroma | 要約プロバイダ／クラウド同期の設定次第で外部へ | Node 20 以上、Bun・uv、シェル rc の PATH 追記、サインイン導線 | 全ツール出力の記録（機微情報の混入、`<private>` タグで除外可）。常駐プロセス。注入トークン |
| frontend-design | なし | なし | なし | なし | スキル本文のコンテキスト消費（約 9.4KB 規模）。効果は主観 |
| skill-creator | なし | なし | 評価スクリプトが `claude -p` を子プロセスで起動しトークンを消費。ブラウザでレポートを開くスクリプトあり | Python 等 | 33KB 級の SKILL.md。評価ループは API／枠を消費 |

---

## 3. 総合評価

- **プラグインの実在・提供元の大半: 概ね正しい。** 9 本とも実在し、いずれも更新が活発で、公式マーケットに 8 本が登録されている（claude-mem のみ個人マーケット）。
- **導入手順の書式: 古い／省略されている。** `@marketplace` の欠落、Superpowers の不要なマーケット追加、「約10秒」という描写（実際はレビュー画面とスコープ選択がある）が現行ドキュメントと合わない。
- **事実の主張: 弱い。** 「5月」の時期は誤り、claude-mem の star は古い、code-review の動作と Chrome DevTools の「既存ログイン」は記述が実態と違う。
- **欠落: コスト・セキュリティ・外部送信。** security-guidance の Opus 呼び出し、claude-mem の常駐と外部連携、Chrome DevTools の統計収集と CrUX 送信、Context7 の外部送信はいずれも記事に無い。効能は全て体験談で、測定値はゼロ。

### 採用するなら

1. まず **LSP（使う言語1つ）** と **skill-creator** のような、副作用が小さく仕様が明確なもの。LSP は先に言語サーバー本体を入れる。
2. **security-guidance** は「追加のトークン費用がかかる Opus 呼び出し」と理解した上で、まず個人環境で試す。社内コードの送信が許されない案件では `SECURITY_GUIDANCE_DISABLE=1` か `ENABLE_CODE_SECURITY_REVIEW=0` を前提にし、案件のデータ取扱い規程と照らす。層ごとに無効化できるので、まず正規表現層だけ有効にする運用も取れる。
3. **code-review** は GitHub の PR を使うチームだけに。投稿先が PR コメントである点を理解して使う。
4. **Context7** は外部にクエリが出る前提で、社内の機密を質問に書かない。フレームワークのバージョン差で困る場面に限定する。
5. **Chrome DevTools MCP** は専用プロファイル（既定）で、ログイン済みの本番・個人アカウントを渡さない。`--no-usage-statistics`／`--no-performance-crux` の採否を決める。
6. **Superpowers** は、重い開発プロセスを採用したい新規開発に限定。小さな修正が多い保守案件では過剰になりうる。
7. **claude-mem** は最後。全ツール使用の記録、常駐プロセス、シェル設定の変更、外部要約・クラウド連携があるため、機密を扱う案件では導入しない。使うなら先に README と `~/.claude-mem/settings.json` で送信先を確認する。
8. どのプラグインも、導入前に詳細画面の「Will install」（hooks・MCP・LSP の一覧）と「Context cost」を確認し、入れたら `/plugin` と実測（トークン・待ち時間）で効果を測る。効かなければ外す。

### 本ノートで裏が取れなかった点

- 記事の URL、および「5月」に何があったかの根拠。
- `@marketplace` を省略した `/plugin install <name>` が通るか。
- 各プラグインの実測のトークン消費・応答時間の増加（ドキュメント上の「Context cost」表示は未確認）。
- claude-mem が外部サービスへ送る具体的な内容と、プロバイダ別のデータ経路。
- Context7 の匿名利用とマニフェストの「Authenticate」表記の食い違いの実挙動。
- security-guidance のパターン層が「API キー貼り付け」を実際に検出する再現（コードは精読していない）。
- 記事中の「21,000 star」がいつの時点の数字か。

---

## 参考リンク

- [Claude Code: Discover and install plugins](https://code.claude.com/docs/en/discover-plugins)
- [Claude Code: Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces)
- [Claude Code: Code intelligence plugins](https://code.claude.com/docs/en/plugins/code-intelligence)
- [Customize Claude Code with plugins（Anthropic、2025-10-09）](https://www.anthropic.com/news/claude-code-plugins)
- [Claude Code CHANGELOG（v2.0.12）](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)
- [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official)（`plugins/security-guidance`、`plugins/code-review`、`plugins/frontend-design`、`plugins/skill-creator`、`external_plugins/context7`）
- [anthropics/claude-code（demo マーケット）](https://github.com/anthropics/claude-code)
- [obra/superpowers](https://github.com/obra/superpowers)
- [upstash/context7](https://github.com/upstash/context7)
- [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp)
- [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem)
