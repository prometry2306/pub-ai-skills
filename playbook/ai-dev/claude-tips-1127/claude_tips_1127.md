# Claude Tips：Anthropic の公開リポジトリ 7 選

作成日：2026-11-27 ／ 7 つの実在確認：2026-12-04

X で話題になった「Anthropic が GitHub に置いている 7 つのリポジトリ」の投稿を、GitHub の公開 API と README で確認して、整理したノートです。

## 要点

- **7 つとも実在し、公開されています**（`anthropics` アカウント。アーカイブされたものはない）。
- ②〜⑦は、名前と紹介のとおりの内容でした。①（`claude-code-playground`）だけは、「設定の実例集」と受け取られやすいのに対し、実体は「mod 3 つ」でした（2 章）。
- 「空のチャットから始めず、コピーして始める」なら、目的に合うものは、次のとおりです。

| やりたいこと | 始めるリポジトリ |
|---|---|
| Word・PDF・スライド・表計算などを、Claude に作らせたい | ② `skills` |
| 公式のプラグインを探して入れたい | ③ `claude-plugins-official` |
| 自分用のエージェントを、立ち上げて動かしたい | ④ `launch-your-agent` |
| 営業・財務・法務などの仕事を、Claude Cowork に任せたい | ⑤ `knowledge-work-plugins` |
| 動くアプリを、丸ごとコピーして始めたい | ⑥ `claude-quickstarts` |
| プロンプトの書き方を、手を動かして学びたい | ⑦ `prompt-eng-interactive-tutorial` |
| mod（画面に UI を足す仕組み）の実例を見たい | ① `claude-code-playground` |

## 1. 7 つのリポジトリ

確認方法：GitHub の公開 API（リポジトリの情報、フォルダの一覧）と、README を読んで、内容を書きました。リポジトリを手元に取り込んだり、動かしたりはしていません。スター数、更新日は、2026-12-04 時点です。

| No. | リポジトリ | 内容 | スター | ライセンス |
|---|---|---|---|---|
| ① | `claude-code-playground` | Anthropic の開発者向け広報チームが共有する「遊び場」。実体は、Claude Code の mod の例 3 つ（2 章）。フック・CLAUDE.md・settings.json の実例は、まだない | 1,528 | Apache-2.0 |
| ② | `skills` | スキル 19 個の公開リポジトリ。Word・PDF・スライド・表計算を作る `docx`、`pdf`、`pptx`、`xlsx` を含む | 204,137 | 多くは Apache-2.0（README の記載） |
| ③ | `claude-plugins-official` | 公式のプラグイン集。`plugins/` に 43、`external_plugins/` に 14 がある。外部連携には、Telegram から Claude Code に話しかける `telegram` も含まれる | 49,100 | Apache-2.0 |
| ④ | `launch-your-agent` | やりたいことを聞き取り、自分用のエージェントを立ち上げて、必要なら定期実行まで進めるスキル。API キーは自分のものを使う。参考実装で、保守はされていない | 1,606 | Apache-2.0 |
| ⑤ | `knowledge-work-plugins` | 営業・マーケ・財務・法務などの仕事を、Claude Cowork に任せるプラグイン集（約 18 のフォルダ） | 37,593 | Apache-2.0 |
| ⑥ | `claude-quickstarts` | 動くアプリの雛形集（10 のフォルダ）。サポート対応の `customer-support-agent`、財務データ分析の `financial-data-analyst` を含む | 22,053 | MIT |
| ⑦ | `prompt-eng-interactive-tutorial` | Anthropic 自身が作った、プロンプトエンジニアリングの対話型の講座 | 40,199 | 表示なし |

### 個別メモ

**② skills**
- 19 個のスキル：`algorithmic-art`、`brand-guidelines`、`canvas-design`、`claude-api`、`doc-coauthoring`、`docx`、`frontend-design`、`internal-comms`、`mcp-builder`、`pdf`、`pptx`、`skill-creator`、`slack-gif-creator`、`theme-factory`、`web-artifacts-builder`、`webapp-testing`、`xlsx` など。
- README は、多くのスキルを Apache 2.0 としています。文書の作成・編集のスキルは、別枠で同梱している、と書かれています。使う前に、ライセンスの記載を確かめてください。

**③ claude-plugins-official**
- `plugins/` の中身の例：`code-review`、`feature-dev`、`commit-commands`、`hookify`、`plugin-dev`、`security-guidance`、`skill-creator`、`ralph-loop`、各言語の LSP（`typescript-lsp`、`pyright-lsp` など）。
- `external_plugins/` の中身：`asana`、`context7`、`discord`、`firebase`、`github`、`gitlab`、`imessage`、`linear`、`playwright`、`serena`、`telegram`、`terraform` など。
- `telegram` は、Telegram の bot を MCP サーバーとして Claude Code につなぎます。bot にメッセージを送ると、サーバーが Claude Code のセッションへ転送します（README の記載）。

**④ launch-your-agent**
- 対象：Claude Managed Agents の上で、何か作りたい、技術者の創業者向けのスキル。
- 使い方：リポジトリを取り込んで、フォルダ内で `claude` を起動し、`/launch-your-agent` を入力します。
- API キー：**自分のアカウントのものを使い**、途中で作成し、ローカルの `.env` に入れます（チャットには入れません）。費用は「数セント」と書かれています。
- 定期実行：成果物に、「タスクが繰り返すなら、定期実行（scheduled deployment）」が含まれます。
- 注意：README は、「参考実装。保守されておらず、貢献も受け付けない」と明記しています。手順を説明しながら進めるため、目的専用のエージェントより、トークンを多く使うとも書かれています。

**⑤ knowledge-work-plugins**
- 主に、Claude Cowork で使う、知識労働者向けのプラグイン集。
- フォルダの例：`sales`、`marketing`、`finance`、`legal`、`human-resources`、`customer-support`、`product-management`、`engineering`、`data`、`design`、`operations`、`productivity`。

**⑥ claude-quickstarts**
- 10 のフォルダ：`agents`、`autonomous-coding`、`browser-toolset`、`browser-use-demo`、`computer-toolset`、`computer-use-best-practices`、`computer-use-demo`、`customer-support-agent`、`financial-data-analyst`、`managed-agents`。

**⑦ prompt-eng-interactive-tutorial**
- フォルダは `Anthropic 1P`（Anthropic の API 用）と `AmazonBedrock`（Amazon Bedrock 用）の 2 つ。

### 使う前に

- 確認できたのは、フォルダの構成と README までです。各リポジトリの中身が、手元で動くかは、確かめていません。
- 保守の状況は、さまざまです。④は「保守されていない」と明記されています。最終 push は、②③⑤が 2026-12 初め、⑥が 2026-11-06、④が 2026-09-23、⑦が 2026-08-28 でした。
- 社内の運用ルールまで知りたい場合は、Anthropic のベストプラクティスをまとめた記事が参考になる、と紹介されています。この記事は、確認していません。

## 2. claude-code-playground（①）の中身

①は、名前から「Anthropic の設定の実例集」と受け取られやすい一方で、中身が違うので、詳しく確認しました。

### 確認した範囲

- 対象：https://github.com/anthropics/claude-code-playground（Apache-2.0、作成 2026-09-25）
- 確認日：2026-11-27。main の最新コミットは `569c528`（2026-10-01、PR #1「Add three example mods」）。2026-12-04 の再確認でも、コミットは増えていません（コミットは 3 つ）。スターは、828 から 1,528 に増えています。
- 確認方法：GitHub の公開 API とファイルを読んだ。README 3 本とマーケットプレイス定義、`token-weather.mjs` の全文、`blast-radius.mjs` の冒頭 150 行を読んだ。`replay-theater.mjs` と `blast-radius.mjs` の残りは未読。
- ローカルへのクローンや、mod の実行はしていない。

### 設定の例ではなく、mod 3 つだけ

「フック・CLAUDE.md・settings.json の例」が置いてあるように見えますが、中身は次のとおりです。

| ディレクトリ | 実際の中身 |
|---|---|
| `claude-code/hooks/` | README のみ。「Coming soon」と書かれている（`CLAUDE.md` を読んで、フックにしたほうが確実なルールを指摘する仕組み） |
| `claude-code/claude-md/` | README のみ。実例のファイルはない |
| `claude-code/settings/` | README のみ。実例のファイルはない |
| `claude-code/workflows/` | README のみ |
| `skills/`、`demos/`、`launch-demos/` | いずれも README のみ |
| **`claude-code/mods/`** | **実体はここだけ。mod 3 つ（blast-radius、replay-theater、token-weather）** |

- README は「Anthropic DevRel（開発者向け広報チーム）が共有する、遊び場」で、公式製品ではありません。保証・サポートはなく、外部からの貢献は受け付けていません。「ここにあるのは『私たちはこうした』であって、『こうすべき』ではない」と明記しています。
- リポジトリ直下の `CLAUDE.md`（1.1 KB）は、このリポジトリ自身の運用ルールで、設定の例ではありません。

### mods とは

- Claude Code 2.1.287 以降で、既定で読み込まれるプラグインの一種（README の記載）。`hooks.json` に `.mjs` のモジュールを登録し、**ツール呼び出しを止める・記録する**、**画面に独自の UI（ペイン、プロンプト上の帯）を描く**ことができます。
- 試し方（1 セッションだけ）：`claude --plugin-dir ./token-weather`。インストールは、`claude plugin marketplace add ./` のあと `claude plugin install <名前>@claude-code-playground-mods --scope user`。

### 3 つの mod の比較

| mod | 何をするか | 使うフック／UI |
|---|---|---|
| **blast-radius** | 危険な Bash（`rm -r`、`git reset --hard`、`git clean`、強制 push、マイグレーション）を止め、影響範囲（消えるファイル、失うコミットなど）を見せて、Proceed／Cancel を選ばせる | `tool.call` で保留、`ui.render`（Pane／AbovePrompt）、`$.process.run` |
| **token-weather** | コンテキストの使用率を、天気（Clear〜Compact soon）とトークン数、直近 12 ターンの棒で、プロンプトの上に表示する | `session.start`、`turn.complete`、`$.session.usage()` |
| **replay-theater** | 直近のターンで Claude が行ったファイル編集を、1 つずつ diff で見直す（`/replay`） | `tool.call` で記録のみ（必ず通す）、`turn.complete`、スラッシュコマンド、Pane |

### 参考になる点

1. **token-weather**：`$.session.usage()` で、ステータスラインと同じ数値（トークン数、ウィンドウ、割合）が取れる。最小（約 130 行）で読みやすく、mod の見本として、最初に読む価値がある。
2. **blast-radius の設計**
   - フックの自前処理は 10 秒までだが、`$` の呼び出し中は数えない。そこで `sleep 0.25` を繰り返して、ボタンの答えを待つ。
   - ペインが置けない狭い端末では、プロンプト上の帯に切り替える。
   - Enter で誤って実行しないよう、Cancel を初期フォーカスにする。
   - パスは引数で渡し、シェルに解釈させない。先頭が `-` のファイル名は `./` を付けて、`find` の動作と誤認させない。
   - エラー・中断・10 分の無応答は、すべて拒否にする（安全側に倒す）。
3. **README の書式（`_template/README.md`）**：「何を示すか」「デモ」「どう作ったか（モデル、プロンプト、**うまくいかなかったこと**）」「実行方法」「制約」「依存関係」の順。「うまくいかなかったこと」が最も役に立つ、と明記している。自分の Skill や資料の README の書式に流用できる。
4. **公開前チェックリスト（`_template/PREFLIGHT.md`）**：社内コード名、内部 URL、顧客データ、秘密情報、商標、依存ライセンス、著作権表記（`Copyright <year>` と `SPDX-License-Identifier`）、クリーンな環境での再現を確認する。資料を公開する前の点検項目として使える。
5. **公開の手順**：非公開の原本リポジトリを正とし、手作業で公開側に反映する。自動で公開する仕組み（CI、ボット、定期実行）は作らない、と明記している。
6. **限界を正直に書く**：blast-radius の README は、捕まえられないもの（`$(...)`、`eval`、`bash -c`、`xargs rm`、`find -delete`、`timeout 5 rm` などのラッパー）を列挙し、「安全網であって、権限の仕組みではない。確実に止めるなら、権限ルールを使う」と書いている。

### 注意点

- **既存のフックとの相互作用（未検証）**：Bash の実行前に、別のフックがコマンドを書き換える環境では、blast-radius がコマンド文字列で危険かどうかを判定するため、書き換え後の文字列が判定に合うかは、実際に試さないと分かりません。
- **プロンプト上の帯は、1 つの mod しか使えない**：token-weather と replay-theater、狭い端末の blast-radius は、同じ帯を取り合います。blast-radius は、帯を取られると Proceed／Cancel が出ず、10 分後に拒否になります。
- **replay-theater**：拒否した編集や、失敗した編集も、記録に残ります（呼び出し時点で記録するため）。MultiEdit 対応は未検証です。
- **動作保証なし**：作者の検証は 2.1.280 まで（`plugin validate` は 2.1.285）。blast-radius の修正後は、テストのみで、実際のセッションでは再確認されていません。
- **インストール前に確認する**：mod は端末上でコードを実行します。使う前に、`.mjs` を読んでから入れてください（README も、レビューを勧めています）。

### 試すなら

- `claude --plugin-dir` で、token-weather だけを 1 セッション試す（影響が最も小さい）。
- blast-radius を、使い捨てのリポジトリで試し、既存の書き換えフックとの相互作用を確認する。
- 未読の `replay-theater.mjs` と、`blast-radius.mjs` の残りを読む。
