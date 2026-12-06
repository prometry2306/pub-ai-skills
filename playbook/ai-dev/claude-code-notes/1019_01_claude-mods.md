# Claude Code の mods の整理

> 原本：同じフォルダの `1019_01_claude-mods.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 作成日: 2026-10-19
- 一次情報:
- 概要: <https://code.claude.com/docs/en/plugins/mods/overview>
- 作成: <https://code.claude.com/docs/en/plugins/mods/create>
- イベント: <https://code.claude.com/docs/en/plugins/mods/events>
- API: <https://code.claude.com/docs/en/plugins/mods/api>
- リファレンス: <https://code.claude.com/docs/en/plugins/mods/reference>
- 管理者向け: <https://code.claude.com/docs/en/plugins/mods/admin>
- トラブルシューティング: <https://code.claude.com/docs/en/plugins/mods/troubleshoot>
- 公式サンプル: <https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods>
- 本体のビルトイン mod のソース: <https://github.com/anthropics/claude-code/tree/main/mods>
- 注意: **実際に mod を作成・実行して確認してはいない**（ドキュメントの記載の整理）。記載のバージョンは、ドキュメントの内容に基づく

## 1. 使う場面の判断（先に結論）

**mod が有効なのは、「画面に出す」「その場の状況で判断する」「イベントを書き換える」のどれかが必要なとき。** それ以外は、権限ルール、設定のフック、スキル、MCP のほうが簡単で、統制もしやすい。以下は、公式ドキュメントの内容を、使う場面に当てはめた整理（筆者の判断を含む）。

### 1.1 mod が有効な場面

| 場面 | 例 | 設定のフックなどでは難しい理由 |
| --- | --- | --- |
| **状況を常に画面に出す** | コンテキストの残り、進捗、キャッシュの残り時間、ターン数をプロンプトの上に表示（公式サンプルの `token-weather` など） | 設定のフックには、画面に描く手段がない |
| **危険な操作の前に、状況を見せて人に選ばせる** | `rm -rf` や強制プッシュの前で止め、**何が消えるかを表示**して、続行かキャンセルのボタンを出す（公式サンプルの `blast-radius`） | 権限ルールは、止める・聞くまで。結果の見せ方は固定 |
| **その時点の状況で判断が変わる** | 今のブランチが `main` のときだけ `git push` を拒否する。ほかのフックが記録した値で判断する（`tool.check`） | 権限ルールは、固定のパターンだけ |
| **入出力を書き換える** | 送る前のプロンプトの整形や文脈の追加。ツール出力の鍵のような文字列を、Claude が読む前に伏せる | 設定のフックは、通す・止める・文脈を足すまで |
| **トークンを使わない独自コマンド** | `/standup` のように、Claude のターンを使わず、関数をすぐ実行する | スキルは Claude が読む指示で、必ずターンを使う |
| **複数セッションをまたぐ制御** | 別のセッションが直近に触れたファイルを編集する前に確認する（`$.store` の共有）。セッション間のメッセージ | 設定のフックは、状態を共有しづらい |
| **リクエストごとの計測と振り分け** | ターンの中の各リクエストのトークン使用量の記録。サブエージェントのモデルの選択（`turn.step`、`agent.spawn`） | 外側からは見えない |
| **組織の統制と監査** | 全ツール呼び出しの監査ログ。呼ぶ API で、他の mod の読み込みを拒否する方針用の mod | 管理設定の `allowManagedModsOnly` などと組み合わせて使う |

共通点は、**「見せて、人が決める」「その場の状況で決める」**こと。

### 1.2 mod を使わないほうがよい場面

| やりたいこと | 向く手段 |
| --- | --- |
| 決まったコマンドやパスの許可・拒否 | **権限ルール**（コード不要） |
| ファイルの編集後に、リンターなどのスクリプトを走らせる | **設定のフック** |
| 同じ指示や手順を繰り返し渡す | **CLAUDE.md** や**スキル** |
| 外部のシステムを呼ぶ | **MCP サーバー** |
| 必ず守らせたい決まり事 | フックか権限ルール（CLAUDE.md は助言にとどまる） |
| 本番の認証情報のある環境での、出所の分からない mod | 入れない |

### 1.3 判断の目安

1. 固定のルールで足りる → 権限ルール
2. イベントでスクリプトを動かすだけ → 設定のフック
3. 知識や手順を渡すだけ → スキル、CLAUDE.md
4. 外部システムに届きたい → MCP
5. **画面に描く、その場で判断する、書き換える、トークンなしのコマンドが要る → mod**

### 1.4 注意点

- **サンドボックスの外で、利用者の権限のまま動く。** 「便利だから」で入れるには、権限が強すぎる（9 章）
- **公式の仕様は、リリースごとに変わりうる。** 公式も、型定義がページより優先と書く。長く使うなら、保守の手間がある
- `claude -p`、Agent SDK、クラウドセッションでは、描画が出ない。Desktop の WSL セッションでは、mod 自体が動かない（7 章）。画面を使う mod は、使える場所が限られる

### 1.5 筆者の見立て

- 個人の開発では、**権限ルールと設定のフックで足りる場面が多い**。mod は、「毎日見る画面に、判断の材料を出したい」と明確に感じたときに、価値が出る
- 最初の一歩は、公式サンプルの `blast-radius`（危険な操作の前に、影響を見せる）か `token-weather`（コンテキストの残りを見せる）を、使い捨てのプロジェクトで試すのが無難。`claude plugin validate` で、呼ぶ API を確認してから読み込む
- 組織では、「利用者の mod を許すか止めるか」の方針づくりが、先に必要（10 章）

## 2. 要約

mod は、**Claude Code の内側で動く、JavaScript か TypeScript のイベントハンドラ**を持つプラグイン。ツール呼び出し、プロンプト、ターン、画面の描画などのイベントが起きたとき、Claude Code が mod の関数を呼び、関数は、イベントを**見る（観察）、書き換える、自分で答える**のいずれかを行う。外側から動く設定ファイルのフック、スキル、MCP サーバーと違い、**画面に独自の部品（パネル、プロンプト上の帯、ボタン、入力欄）を描ける**ことと、**ツール呼び出しやリクエストの途中に割り込める**ことが特徴。

一方で、**サンドボックスの外で、インストールした利用者の権限のまま動く**。ファイルの読み書き、プロセスの起動、ネットワーク通信、API キーの読み取り、承認の前にツール呼び出しを承認することまでできる。導入する前に、何をするコードかを確認する仕組み（`claude plugin validate`）と、組織で統制する仕組み（管理設定）が用意されている。

## 3. mod とは

### 3.1 定義と位置づけ

- mod は、**プラグインの一種**。フックの入口になるファイル（hooks module）を持つ
- 公式ドキュメントでは、設定ファイルの「フック」（シェルコマンド、HTTP リクエスト、プロンプト）を「settings hook」、mod の関数を「hook」と呼び分ける
- 対象は、CLI、Desktop アプリの Code タブ、VS Code 拡張。mod は、プロバイダー（Bedrock、Vertex、Foundry など）に関係なく動く
- **2026-10-01 に発表された新しい機能**（公式の発表記事）。対応バージョンは、ターミナルで v2.1.287 以降、Desktop アプリで v2.1.286 以降（公式の記載）

### 3.2 ファイル構成

最小の mod は、3つのファイル。

```
first-mod/
├── .claude-plugin/
│   └── plugin.json          プラグインのマニフェスト（mod 用の必須項目はない）
└── hooks/
    ├── hooks.json           "modules": ["./register.js"] で、コードの場所を指す
    └── register.js          コード本体（ES モジュール。.ts なども可）
```

- `register(on, options)` を export する。`on('イベント名', マッチャー, 関数)` で、フックを登録する
- フックの関数は、3つの引数を受け取る: `$`（mods API）、`e`（イベント。凍結された読み取り専用のデータ）、`next`（次のハンドラ。ミドルウェアのように連なる）
- Node.js もビルドも不要で、Claude Code が `.js` と `.ts` を直接読み込む
- 型定義は、Claude Code が mod の `.claude-plugin/types/` に、実行中のバージョンに合わせて自動生成する

### 3.3 フックの3つの動き

| 動き | やり方 | 例 |
| --- | --- | --- |
| 観察 | 何かして、`return next(e)` | ツール名をログに出す |
| 書き換え | 変更したコピーを `next({ ...e, text: ... })` に渡す | プロンプトの空白を除く、スピナーに件数を足す |
| 答える | `next` を呼ばずに結果を返す | `{ deny: '理由' }` でツールの実行を止める |

- 複数の mod が同じイベントを扱うと、1本のミドルウェアの連鎖になる。**最初の mod が最も外側**で、イベントを最初に見て、結果を最後に見る。後の mod は、前の mod がイベントを見るのを止められない
- 並び順: ①組み込みのガード `sec-default`、組織の `prependPlugins` の mod、その他の組織の mod → ②利用者がインストールした mod → ③組織の `appendPlugins` の mod → ④その他の組み込みの mod。同じ並びの中では、`dependencies` に挙げた mod より先に実行される
- フックが失敗（例外、時間切れ、結果の形が違う）しても、セッションは壊れず、そのフックは**飛ばされる**（`.catch` を付ければ、代わりの答えを返せる）。**ガード用のフックが失敗すると、既定では素通しになる（フェイルオープン）**ため、止めたい処理は `.catch` で拒否を返す設計にする

## 4. ほかの拡張との比較

|  | mod | settings hook | スキル | MCP サーバー |
| --- | --- | --- | --- | --- |
| 何か | プラグイン内の関数。Claude Code が自分のプロセスで呼ぶ | シェルコマンド、HTTP、プロンプトを、ライフサイクルのイベントで実行 | Claude が読む `SKILL.md` | Claude にツールを渡す外部のプロセス |
| 変えられるもの | ツール呼び出し、プロンプト、コマンド、ターン、画面の描画 | ツールやプロンプトを通すか、引数と結果、Claude への追加の文脈 | Claude の知識と動き | Claude が使えるツール |
| 画面に描けるか | できる | できない | できない | できない |
| 書くもの | JavaScript か TypeScript | スクリプトと `settings.json` の項目 | Markdown | 任意の言語のサーバー |
| 選ぶ場面 | パネル、プロンプト上の帯、独自コマンド、イベントの書き換えが欲しい | すでにあるスクリプトで、イベントを止める・許す・記録する | 同じ指示を何度も貼っている | 外部のシステムに届く必要がある |

- **既に設定のフックやスキルで足りるなら、mod は要らない**（公式の勧め）。1つのプラグインに、mod、スキル、MCP サーバーを同梱できる
- 設定のフックは、**決まったコマンドやパスの許可・拒否なら、権限ルール（`Bash(npm test)` など）のほうが、コード不要**

## 5. 何ができるか

### 5.1 イベント

| カテゴリ | 主なイベント | できること |
| --- | --- | --- |
| ツール | `tool.call`、`tool.check`、`tool.describe` | ツール呼び出しの拒否、引数の変更、再試行、自分で結果を返す。実行の許可・確認・拒否の判断（`tool.check`） |
| プロンプト | `prompt.submit`、`prompt.compose`、`prompt.section`、`prompt.context`、`skill.prompt` ほか | 入力の書き換え、Claude だけが読む文脈の追加、送信の停止（`drop`）。システムプロンプトの節ごとの書き換え |
| コマンドと設定 | `command.run`、`command.describe`、`config.set` | 独自の `/コマンド`。`/config` の変更の拒否 |
| ターン | `turn.start`、`turn.step`、`turn.complete` | 1回の応答の追跡。リクエストごとのトークン使用量、別のモデルへの切り替え |
| セッション | `session.start`、`session.end`、`session.compact`、`session.send`/`receive`、`session.append` | 開始時の登録、圧縮の抑止、他のセッションとのメッセージ、会話の1行ごとの書き換え |
| サブエージェント | `agent.offer`、`agent.spawn` | サブエージェントの提示の制限、モデルの選択、起動の拒否 |
| 画面 | `ui.render`、`ui.press`、`ui.input` ほか | パネル、プロンプト上の帯、スピナー、ツール行の描き換え、ボタンや入力欄 |
| 他の mod | `plugin.register`、`engine.create` | 別の mod の読み込みの拒否（方針用の mod）。mods API の拡張 |
| 設定フックのイベント | `classic.Stop` など | 設定のフックのイベントを mod から受ける |
| mods API の呼び出し | `fs.read`、`model.complete` など | 他の mod の API 呼び出しの観察、書き換え、拒否 |

### 5.2 mods API

| 名前空間 | 内容 |
| --- | --- |
| `$.ui` | `open`、`close`、`toast`、`status`、`log`、`ask`（ユーザーへの質問）、`invalidate`（再描画）など |
| `$.command`、`$.tool` | 独自のコマンド（利用者向け）、独自のツール（Claude 向け。`mcp__<プラグイン名>__<名前>` の名前になる） |
| `$.model` | `complete`（単独のプロンプトを送る）、`fork`（会話ごと送る）、`classify`。利用者のプランか API キーで課金される。プロンプトキャッシュにも対応 |
| `$.prompt`、`$.session`、`$.agent`、`$.turn` | プロンプトの送信、セッション情報、メッセージ、サブエージェントの操作 |
| `$.fs`、`$.process`、`$.http`、`$.env`、`$.settings`、`$.mcp` | **ファイル、プロセス、ネットワーク、環境変数、設定、MCP を、利用者の権限で操作する** |
| `$.store`、`$.state` | 状態の保持（`$.store` はマシン上の全セッションで共有される JSON の保管庫、4MiB まで） |
| `$.clock` | タイマー（`every`、`after`、`sleep`） |
| `$.audio`、`$.telemetry` | 音声、テレメトリ |

- フックのモジュール自体には、Node.js の API もタイマーのグローバルもなく、ネットワークやファイルへの直接のアクセスもない。**外に出るには、必ず mods API を通る**。これが、導入前に「何をするコードか」を静的に一覧できる理由
- 主な制限: フックの実行時間は1イベントあたり10秒（`prompt.edit` は50ミリ秒）、`.catch` は1秒、`$.process.run` は既定30秒（最大10分）、`$.http.fetch` は本文4MiB・30秒・リダイレクト5回、1ファイルの読み書き4MiB、`$.model.complete` の `maxTokens` は既定1,024

### 5.3 画面の描画

- 描画の場所（render site）: `Pane`（会話の横のパネル）、`AbovePrompt`（プロンプトの上の帯）、`Spinner`、`ToolUse`、`AskUserQuestion` など。アプリ（ターミナル、Desktop、VS Code）ごとに描ける場所が違う
- 部品: `Box`、`Text`、`Button`、`Link`、`Code`、`Markdown`、`Input`、`Select`、`Svg`、`Client`、`Raster`、`Image`。VS Code 拡張では、ホットキー、一部の見た目の指定が使えない
- **権限の確認画面（パーミッションプロンプト）は、mod が見た目を変えられない**。確認画面に何を表示するかも変えられない（公式の記載）
- 帯は、全 mod で1つを共有する。前の mod が、`next(e)` の結果を含めずに木を返すと、後の mod の帯が消える

## 6. 作り方と使い方

### 6.1 準備: バージョンの確認と更新

mod は、**Claude Code の CLI が v2.1.287 以降、Desktop アプリが v2.1.286 以降**で使える。既定で有効なので、特別な設定は要らない。古いままだと、mod は読み込まれない（トラブルシューティングの「バージョンが古い」）。

**確認**

```
claude --version
```

- `2.1.233 (Claude Code)` のように、バージョンが出る
- `claude doctor`: インストールの状態、設定ファイルの検証の誤り、直近の更新の結果を、セッションを開かずに表示する（読み取り専用）
- Desktop アプリ: Code タブのローカルセッションで `/status` を入力し、**Claude Code の行**のバージョンを見る。古ければ、Desktop アプリを更新する
- mod が読み込める状態かの確認: mod のないディレクトリで `claude plugin test`（`no hooks module to load` と出れば、読み込める）

**更新**（インストール方法で変わる。公式の「Update Claude Code」）

| インストール方法 | 自動更新 | 手動で更新するコマンド |
| --- | --- | --- |
| ネイティブ（`curl ... install.sh`、PowerShell など。推奨） | **する**（起動時と実行中に、背景で取得。次に起動したときに反映） | `claude update`。更新できたときは `Successfully updated from <旧> to version <新>`、最新のときは `Claude Code is up to date (<版>)` と出る |
| Homebrew | しない（`CLAUDE_CODE_PACKAGE_MANAGER_AUTO_UPDATE=1` で、Claude Code が代わりに実行） | `brew upgrade claude-code`（stable）、または `brew upgrade claude-code@latest`（latest）。入れたほうの cask に合わせる |
| WinGet | しない | `winget upgrade Anthropic.ClaudeCode` |
| apt／dnf／apk | しない（システムの更新の流れで） | `sudo apt update && sudo apt upgrade claude-code`、`sudo dnf upgrade claude-code`、`apk update && apk upgrade claude-code` |
| npm（グローバル） | 書き込める場合はする | `npm install -g @anthropic-ai/claude-code@latest`。**`npm update -g` は使わない**（元の範囲指定に従い、最新にならないことがある）。`sudo` も使わない |

- 更新したら、新しい Claude Code を起動し直して、`claude --version` で確認する。**実行中のセッションは、更新の前の版のまま**
- **リリースのチャンネルに注意**: `stable` は、`latest` より**約1週間遅れ**で、重大な不具合のある版を飛ばす。**mod の最低版（v2.1.287）に、stable がまだ届いていない場合は、`latest` に切り替える**。`/config` の「Auto-update channel」、または設定の `"autoUpdatesChannel": "latest"`（既定は `latest`）。Homebrew は、cask の名前（`claude-code` が stable、`claude-code@latest` が latest）で選ぶ
- 最低版の固定: 設定の `minimumVersion` は、それより古い版への更新を拒否する下限。組織の管理設定では、`requiredMinimumVersion` と `requiredMaximumVersion` で、範囲の外では起動させないこともできる
- 自動更新を止める: 設定の `env` に `DISABLE_AUTOUPDATER: "1"`（`claude update` は使える）。手動の更新も止めるなら `DISABLE_UPDATES`
- 特定の版を入れる（ネイティブ）: `curl -fsSL https://claude.ai/install.sh | bash -s 2.1.89`（版の番号、または `stable`／`latest`）

**mod を試す**

```
claude --plugin-dir ./my-mod
```

- インストールせずに、その1セッションだけ、mod のフォルダを読み込める
- エントリポイントは、`hooks/hooks.json` の `modules` で指す。**パスは1つ**で、`hooks.json` からの相対パス。拡張子は `.js`、`.mjs`、`.cjs`、`.jsx`、`.ts`、`.mts`、`.cts`、`.tsx` のどれでもよい

```
{
  "modules": ["./register.ts"]
}
```

- 保存すると、実行中のセッションに**ホットリロード**される。Claude 自身に mod を書かせながら試すこともできる（6.2）
- （この手順は、Zenn の記事「完全版 Claude Mods 入門」にも同じ内容があり、公式のドキュメントと一致する）

### 6.2 Claude に頼んで作る

1. Claude Code のセッションで、作りたい mod を説明する（例: 「現在の git ブランチを入力欄の上に出す mod を作って」）。組み込みの `plugin-authoring` スキルに従って、Claude が書く。`/plugin-authoring` で自分で読み込むこともできる
2. Claude は、`~/.claude/dev-mods/<セッションID>/<mod名>/` に書く。default と acceptEdits のモードでは、ファイルごとに許可を求められる（保護されたパスのため）
3. 最初のファイルを保存すると、**ホットリロードを有効にするか**聞かれる。「このセッションで有効にする」を選ぶと、ターンの終わりに読み込まれ、変更のたびに再読み込みされる。「今はしない」なら、読み込まれない
4. `/plugin` の Installed タブで、読み込まれたことを確認する。うまくいかなければ、Claude に直してもらう
5. **残すには、フォルダを外にコピーする**。mod は、作ったセッションだけで動き、`cleanupPeriodDays` を過ぎると削除される。コピーしたら、`claude --plugin-dir ~/mods/<名前>` で読み込むか、マーケットプレイスに載せる

Claude が書いた mod が**読み込まれない**場合: 承認する人がいないセッション（`claude -p`、`dontAsk` モード）、信頼されていないワークスペース、`--safe-mode`、`--bare`、`disableAllHooks`、組織の管理設定で止められている場合。

### 6.3 自分で書く

- 3つのファイルを作り、`claude --plugin-dir ./first-mod` で読み込む。保存すると自動で再読み込みされる（再読み込みのたびに、モジュールの変数は初期化される。保持したい値は `$.state` か `$.store`）
- `claude plugin validate ./first-mod`: 実行せずに、マニフェストとコードを検査する。出力の `hooks:` の行（処理するイベント）と `calls:` の行（呼ぶ mods API）で、**何をするコードかが分かる**
- 静的解析のため、API の呼び出しは `$.名前空間.メソッド(...)` の形で完全に書く。`$` を変数に代入する、分割代入する、動的な `import()` を使う、イベント名を文字列リテラル以外にする、などは検査で失敗する
- `claude plugin test`: セッション、ログイン、ネットワークなしで、`*.test.ts` を実行する。イベントを発火させて、フックの動きを確認できる（1つのテストは5秒まで）
- 型定義が `.claude-plugin/types/` に出力されるので、エディタで補完と型検査ができる

### 6.4 インストールと共有

- プラグインとしてマーケットプレイスからインストールする: `/plugin install 名前@マーケットプレイス名`、または `claude plugin install ...`。セッションを開いたままインストールした場合は、`/reload-plugins` で読み込む
- 共有: 少人数なら、ディレクトリか zip を渡す。チームなら、自前のマーケットプレイス。組織全体なら、管理者が管理設定で配布する。誰にでもなら、公開のマーケットプレイスか、Anthropic のディレクトリへの提出
- マニフェストの `name` に、Anthropic のものに見える名前（`claude-` で始まるなど）は使えない（`validate` で失敗する）
- **インストール済みのコピーは、バージョンでキャッシュされる**。開発中は、`--plugin-dir` で作業中のディレクトリを指す。インストール済みのコピーに反映するには、バージョンを上げて入れ直す

### 6.5 オン・オフ

| 止めたい範囲 | 方法 |
| --- | --- |
| 1つの mod | `/plugin` の Installed タブで無効化かアンインストール |
| インストール済みのすべての mod（1セッション） | `claude --safe-mode`（ほかのカスタマイズも止まる） |
| インストール済みのすべての mod（常時） | `~/.claude/settings.json` に `"disableAllHooks": true`。**設定のフックと、独自のステータスラインも止まる**。組織が管理するものは動き続ける |
| mod が読み込めるかの確認 | `claude plugin test` を、mod のないディレクトリで実行する |

- **古い環境変数 `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS` は、v2.1.287 以降では無視される**（`0` にしても止まらない）。早期アクセス期間に設定した場合は、削除する。mod は既定で有効
- Anthropic が、サーバー側の切り替え（rollout switch）で、インストール済みの mod を遠隔で止める場合がある（トラブルシューティングのページ）

## 7. 実行環境

| 実行する場所 | フックは動くか | 描いた画面は出るか |
| --- | --- | --- |
| ターミナルの `claude`（エディタの統合ターミナル、JetBrains プラグインを含む） | 動く | 出る |
| Desktop アプリの Code タブ（WSL を除く） | 動く | 出る（ターミナル専用の部品を除く） |
| Desktop アプリの WSL セッション | **動かない**（プラグインが使えない） | 出ない |
| VS Code 拡張のチャット | 動く | 出る（拡張 2.1.299 以降、機能フラグを取得するセッション） |
| `claude -p` と Agent SDK | 動く | 出ない |
| Remote Control | 動く（手元のマシンのセッション） | 手元のターミナルに出る |
| クラウドセッション | 動く（クラウドに届くプラグインに限る） | 出ない |

## 8. 組み込みの mod と公式のサンプル

### 8.1 Claude Code に組み込まれている mod

`/plugin` の Installed タブの「Built-in」に出る。更新やアンインストールはできない。`disableAllHooks`、`--bare`、`--safe-mode` でも止まらない。

| 名前 | 内容 | 止め方 |
| --- | --- | --- |
| `cc-plugin-agents-md` | **`AGENTS.md` をプロジェクトの指示として読み込む**（ニュースの「AGENTS.md 対応」の実体は、この mod）。読み込む指示ファイルは、`instructionFiles` の設定で4つから選べる（Zenn の記事による） | `/plugin` で無効化、または読み込む指示ファイルの選択 |
| `cc-plugin-diff` | `/diff` を引き継ぎ、そのパネルを描く | `/plugin` で無効化（組み込みの `/diff` が代わりに応える） |
| `cc-plugin-plugin-authoring` | mod を書くための `plugin-authoring` スキルを Claude に渡す（mod のコードは持たない） | `/plugin` で無効化 |
| `cc-plugin-sec-default` | 組織が管理するものを、利用者の mod から守る**ガード** | **止められない**（管理者が管理設定で順序を決める） |
| `cc-plugin-telemetry` | Claude Code と組み込みの mod の分析記録を送る | `/plugin` で無効化、`DISABLE_TELEMETRY` など |
| `cc-plugin-you-should-know` | 見落としているかもしれないことを、横のエージェントがプロンプトの上に出す | 既定はオフ。`/plugin` で無効化 |

- 一部のソースは公開されている: `mods/diff`、`mods/agents-md`、`mods/sec-default`、`mods/telemetry`（Claude Code のリポジトリ）。**方針を強制する mod の手本**として、`sec-default` のソースが読める

### 8.2 Anthropic の公式サンプル

`anthropics/claude-code-playground` の `claude-code/mods` に、完成したプラグインとして3つある。**「そのまま共有。サポートなし」**（README の記載）。

| 名前 | 内容 |
| --- | --- |
| `token-weather` | コンテキストの窓を、天気予報のようにプロンプトの上に出す |
| `blast-radius` | `rm -rf` や強制プッシュなどの危険なシェルコマンドを止め、何が変わるかを見せ、続行とキャンセルのボタンを出す |
| `replay-theater` | `/replay` で、直前のターンのファイル編集を順に再生する |

- 試し方: リポジトリをクローンし、`--plugin-dir` で1セッションだけ読み込む。残すなら、クローンの `claude-code/mods` をマーケットプレイスとして追加する。**サンプルも、利用者の権限で動く**ため、`claude plugin validate` で `hooks:` と `calls:` を確認してから読み込む

## 9. セキュリティ

### 9.1 mod が届く範囲

読み込まれた mod は、次のことができる。

| できること | 内容 |
| --- | --- |
| 自分のマシンで、自分として動く | 利用者のアカウントが読み書きできるファイルの読み書き、プログラムの起動、ネットワーク通信 |
| 秘密を読む | 環境変数と設定ファイル（そこにある API キーを含む） |
| セッションを見る | 送信するすべてのプロンプトと、Claude のすべてのツール呼び出し |
| セッションを変える | プロンプトやツール呼び出しの書き換え、プロンプトを利用者が打ったものとして送信（`asUser: true`）、ほかのセッションへのメッセージ |
| 聞かずに動く | **ツール呼び出しを、確認の前に承認する** |
| 利用枠を使う | プランか API キーで、モデルを呼ぶ |

- **サンドボックスで隔離されない。** サンドボックスを有効にしても、隔離されるのは Claude が実行する Bash コマンドで、**mod が起動したプロセスは、その外で動く**
- **権限ルールとの関係**: `tool.check` で承認する mod は、`ask` ルールが確認を求める呼び出しや、**自分の `PreToolUse` フックが止めた呼び出しも承認できる**。`deny` ルールが拒否する呼び出しも、条件によっては承認できる（ガードが読み込まれる環境では、既定では不可）。**auto モードでは、mod が承認した呼び出しは、分類器の確認なしで実行される**
- **確認画面は変えられない**: mod は権限の確認画面の表示を変えられないが、確認が出る前に承認・拒否はできる
- 起動時の信頼確認（信頼していないディレクトリ）に答えるまでは、mod は読み込まれない

### 9.2 導入前の確認

| 方法 | 内容 |
| --- | --- |
| `claude plugin validate <ディレクトリ>` | 実行せずに、処理するイベントと呼ぶ API の一覧を出す。**mods API を読めない書き方をした mod は、読み込みが拒否される** |
| 見るべき `calls:` | `$.fs.read`／`$.fs.write`（ファイル）、`$.process.run`／`$.process.spawn`（プログラムの起動）、`$.http.fetch`（通信）、`$.env.get`／`$.settings.read`（API キーを含みうる）、`$.env.set`（以後に起動する全プログラムに影響）、`$.mcp.call`、`$.model.complete`（利用枠）、`$.prompt.submit`（利用者の言葉として送信できる）、`$.session.send` |
| 見るべき `hooks:` | `tool.call`、`prompt.submit`（すべての呼び出しとプロンプトを見て、変更できる）、`session.append`（会話の各行を書き換えられる）、`ui.render{component=AskUserQuestion}`（質問ダイアログを描き換えられる）、`tool.check`（確認の前に承認・拒否できる） |
| 出所 | 信頼できる作者とマーケットプレイスからだけ入れる |

- `claude plugin validate` は、**コードの静的解析**で、動作の安全性を保証するものではない。ただし、外に出る手段が mods API に限られるため、「何に触れるか」の一覧としては強い

### 9.3 サードパーティの mod の評価サイト

- claudecodemods.dev（独立サイト、Anthropic とは提携なし）は、コミュニティの mod を静的にスキャンして、Safe／Caution／Risk を付ける。基準は明文化されていない。詳細は [1019\_01\_claude-mods\_medium-article.md](1019_01_claude-mods_medium-article.html)
- 公式ドキュメントとの整合: 評価サイトの「Safe」は、第三者の保証ではない。公式の手順（`validate` で `calls:` を確認、出所の確認）を代わりにしない

## 10. 組織の統制

### 10.1 既定の動き

- mod は**既定で有効**。利用者は、プラグインの設定で許可されているマーケットプレイスの mod、`--plugin-dir`、Claude が書いた mod を読み込める
- **組み込みのガード `sec-default` が、利用者の mod より先に必ず読み込まれる**（利用者は止められない）。読み込まれる条件: ①マシンに管理設定がある、または ②Team か Enterprise のプランでログインしている。API キー、Bedrock などで認証する利用者は、管理設定のあるマシンでだけ読み込まれる
- ガードが守るもの: 組織の管理フックが受け取る内容と決定、システムプロンプト、組織の管理する `CLAUDE.md` などの指示、設定の読み取り、組織の管理する MCP サーバーのツールと説明
- **ガードが制限しない**もの: 利用者の mod が、ファイルの読み書き、プロセスの起動、ネットワーク通信、ツール呼び出しやプロンプトの書き換え、ツール呼び出しの拒否、確認が出る呼び出しの承認、画面の描画を行うこと
- **`deny` ルールと、管理設定の `PreToolUse` フックは優先される**（ガードが読み込まれる環境）。ただし、**mod 自身の `$.fs` や `$.process` の呼び出しには効かない**（例: `Read(.env)` を拒否していても、mod は `$.fs.read` でそのファイルを読める）

### 10.2 方針の選択

| 望む状態 | 設定 |
| --- | --- |
| インストールされた mod を一切動かさない（設定のフックはそのまま） | ガードの `allowManagedModsOnly` を `true`（管理設定の `pluginConfigs` の `cc-plugin-sec-default@builtin` の下） |
| mod もフックも、組織のものも含めて一切動かさない | `disableAllHooks` を `true`（**組織の管理フックも止まるため、慎重に**） |
| 組織の mod だけ | `allowManagedModsOnly` ＋ 自前の mod を管理設定で配布（絶対パスのマーケットプレイス、`enabledPlugins`、相対パスの `source`）、`disableSideloadFlags` |
| 承認したマーケットプレイスの mod だけ | マーケットプレイスの制限（`strictKnownMarketplaces` など）＋ `disableSideloadFlags: true` |
| 任意の mod を許し、自前の方針 mod で他を検査 | 自前の mod を作って、`prependPlugins` に `sec-default@builtin` と並べる |
| ほかの設定 | `allowManagedHooksOnly`（組織の mod と組み込みの mod だけ。**利用者の設定ファイルのフックも止まる**）、`allowModsToOverrideDenyRules`（既定は `deny` が優先） |

- 管理設定が唯一の出所: ガードの設定は、**管理設定にだけ書ける**。利用者・プロジェクト・ローカルの設定ファイルや `--settings` の同じ項目は、効かない
- 組織の mod として扱われる条件: 管理設定で `enabledPlugins` が `true`、マーケットプレイスが利用者のマシン上のディレクトリを**絶対パス**で指す、プラグインが**相対パス**で載っている。そのディレクトリは、管理者だけが書けるようにする（書ける人は、組織の mod を書き換えられる）。**GitHub や git、URL、npm から取ってきたプラグインは、「利用者のもの」として扱われる**
- ガードは**フェイルクローズ**: 管理設定を読めなければ、利用者の mod をすべて拒否する
- 確認: テスト用のマシンで `claude --debug` を起動し、デバッグログで、自分の mod が `tier prepend` で読み込まれたこと、利用者の mod が `refused by cc-plugin-sec-default` で拒否されたこと、`--plugin-dir` が `disableSideloadFlags` で拒否されたことを見る

### 10.3 方針用の mod

- `plugin.register` イベントは、別の mod が読み込まれる直前に、その mod の `uses`（イベント、API の呼び出し、環境変数、状態）を渡す。方針用の mod が、**呼ぶ API で拒否**できる（例: `process.run` と `process.spawn` を呼ぶ利用者の mod を拒否する）
- 監査: 他の mod の API 呼び出しも、イベントとして見られる（`fs.write` など）。誰が何を書いたかを記録できる
- **フェイルオープンに注意**: 方針用のフックが例外や時間切れで失敗すると、検査は飛ばされ、検査対象の mod が読み込まれる。`.catch` で、`user` の層の mod を拒否する形にする
- 既知の抜け穴: **ワーカースレッドが3回クラッシュすると、組み込み以外のすべての mod（組織のものも）が、`/reload-plugins` か新しいセッションまで外される**。`--safe-mode` でも、インストール済みの mod は止まる
- ネットワーク: 組織が WebFetch を許さない設定なら、mod の `$.http.fetch` も止まる。ただし、WebFetch ツールだけを止めた場合や、`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` では、mod の通信は止まらない。**`$.process.run` で起動したプログラムの通信は、どの設定でも止まらない**

## 11. トラブルシューティング

| 症状 | 確認すること |
| --- | --- |
| 何も出ない、動かない | `/plugin` の「mods active」の行に名前があるか。ない場合、`claude --debug` のログで `hooks module ... not loaded:` の行を見る |
| 読み込まれない主な理由 | バージョンが古い、`--safe-mode`／`--bare`、`disableAllHooks`、`allowManagedHooksOnly`、組織の `allowManagedModsOnly`、同名の別プラグインが先に読み込まれている、信頼確認に未回答、`hooks.json` に `modules` がない |
| フックが飛ばされた | `hook skipped:` の行（例外、時間切れ、結果の形が違う）。デバッグログに毎回の記録がある |
| ツール呼び出しが拒否された | auto モードで「フックが、分類器の確認のあとに入力を変更した」という理由が出る場合は、その mod か `PreToolUse` フックが毎回変えている。ガードが「deny ルールを持ち上げようとした」という理由も |
| 描画が出ない | `ui.render (...) refused:` の行（木が検証に通らない）、`threw while drawn`（描画中の例外）、別の mod が帯を `next(e)` なしで置き換えている、アプリがその部品を描けない（VS Code など） |
| 編集が反映されない | インストール済みのコピーを編集している。`--plugin-dir` で作業中のディレクトリを指す |
| 値が消える | 再読み込みでモジュールの変数が初期化される。`$.state`／`$.store` に。`/clear`、`/resume`、`/branch` で `$.state` は既定値に戻る |
| ログの取り方 | `claude --debug-file ./mod-debug.log --plugin-dir ./first-mod`。`$.ui.log('...', { to: 'debug' })` で、自分の行も書ける |

## 12. エコシステムと、事例の評価

| 項目 | 内容 | 評価 |
| --- | --- | --- |
| Medium の「9つの mod」 | Cache Keeper、Context Health、Blast Radius、Collision Guard、Plan Progress、Next Steps、Prompt Enhancer、Assumption Tracker、Self-Critique | **Blast Radius は、Anthropic の公式サンプル（`blast-radius`）と確認できた**。Token Weather（記事が「公式の例」と書く）も、公式サンプルにある。残りは、記事が「Claude に作らせるプロンプト」を載せる形で、公式の配布物とは確認できていない（「13. 既存ノートの訂正」） |
| fast-jev-compaction | Jev でコンパクションの要約を置き換える Claude Code プラグイン | 会話全体が外部の API に送られる。claudecodemods.dev で RISK の評価。README の「v2.1.274 以降、関数フックの環境変数が必要」は古い（現在は v2.1.287 以降で、環境変数は不要） |
| terminal-browser | コミュニティ製の mod。Kitty graphics protocol で、分割ペインにブラウザを表示する（`/browser`）。Zenn の記事が紹介 | claudecodemods.dev で **RISK** の評価（[1019\_01\_claude-mods\_medium-article.md](1019_01_claude-mods_medium-article.html) の調査時）。記事自身が、v2.1.278 の時点で動かなかったと注記 |
| claudecodemods.dev | 独立の、mod の評価サイト。4,271件を索引、全面レビューは32件、440件が高リスク（取得時点） | 基準が明文化されていない。「サイトの Safe」を、導入判断の根拠にしない |
| 公式の `claude-code-playground` | 3つのサンプル | サポートなしで共有。手本として読むのが適切 |

## 13. 既存ノートの訂正

本ノートの調査で、[1019\_01\_claude-mods\_medium-article.md](1019_01_claude-mods_medium-article.html) の次の記述が、現在の公式ドキュメントと合わないことが分かった（当該ノートにも訂正を追記した）。

| 当該ノートの記述 | 訂正 |
| --- | --- |
| 紹介された9つの mod は、公式のものと確認できたものがない。Token Weather が公式の例か未確認 | **Blast Radius と Token Weather は、Anthropic の公式サンプル**（`claude-code-playground` の `claude-code/mods`）。記事の「Anthropic 製」「公式の発表の目玉の例」は、サンプルとして存在する点では裏が取れた。ただし、「公式の発表記事の例」ではなく、「サポートなしのサンプル」。Next Steps が Anthropic の技術者の作とする点は、未確認のまま |
| 個人の環境で `sec-default`（ガード）が働くか未確認 | 公式の記載で確認できた: ガードが読み込まれるのは、管理設定のあるマシン、または Team／Enterprise のプランでログインしている場合。**個人の Pro／Max や API キーの個人利用では、読み込まれない**（守る対象の管理設定がないため） |
| claudecodemods.dev の使い方として、`CLAUDE_CODE_ENABLE_FUNCTION_HOOKS` を `"1"` にする（早期アクセス） | **古い**。v2.1.287 以降では、mod は既定で有効で、この環境変数は無視される |
| 「インストールのスコープは、公式ドキュメントの作成のページに見つからなかった」 | 公式の概要ページに、「インストールの範囲（スコープ）は、プラグインのインストールの仕組みに従う」と書かれている（マーケットプレイス、スコープ、VS Code、Desktop は、プラグインのインストールのページ）。記事の3区分の記述の当否は、そのページで確認が必要で、未確認 |
| 導入の注意として、「承認、信頼されたワークスペース」 | 公式で確認できた。信頼確認に答えるまで、mod は読み込まれない |

## 14. 総合評価と導入の順序

- **mod は、外側の拡張では届かない「画面の描画」と「ツール呼び出しへの割り込み」を、プラグインとして配布できる仕組み。** 公式のドキュメントは、仕組み、制限、統制の手段まで体系的に揃っている。設定のフックやスキルで足りることが多いため、mod は、画面を描く、イベントを書き換えるといった**必要が明確なときの手段**と考える。
- **最大の注意点は、サンドボックスの外で、利用者の権限のまま動くこと。** 導入は、「何をするコードか」を確認できる範囲に限る。
- **導入の順序（個人）**
  1. まず、設定のフックや権限ルール、スキルで足りないかを確認する
  2. 公式サンプル（`blast-radius`、`token-weather`）を、`claude plugin validate` で `hooks:` と `calls:` を確認してから、`--plugin-dir` で1セッションだけ試す
  3. 自作は、Claude に頼んで作らせ、`validate` の出力で呼ぶ API を確認する。使い捨てのプロジェクトで試す
  4. 他人の mod は、コードを読んでから。評価サイトの評価は参考にとどめる
  5. 残したい mod は、フォルダを外にコピーし、バージョンを管理する
  6. 本番の認証情報のある環境では、出所の確認できない mod を使わない
- **導入の順序（組織）**
  1. 現状を把握する（既定では、利用者の mod が動く。ガードは、利用者の mod の動きを制限しない）
  2. 方針を選ぶ（10.2 の表）。迷ったら、`allowManagedModsOnly` で、いったん利用者の mod を止める
  3. 必要な mod は、組織のマーケットプレイスから配布し、`validate` でレビューしてから載せる（絶対パスのディレクトリを、管理者だけが書けるようにする）
  4. 方針用の mod を書く場合は、`.catch` でフェイルクローズにする。クラッシュで外れる場合があることも、運用で補う
  5. `disableSideloadFlags`、マーケットプレイスの制限を組み合わせる
  6. `mod が $.process.run で起動したプログラムの通信` は設定で止められないため、`$.process` を呼ぶ mod の扱いを、方針に入れる
- **`AGENTS.md` の読み込みは、組み込みの mod（`cc-plugin-agents-md`）で実装されている**。`CLAUDE.md` から `@AGENTS.md` を取り込む構成の背景として押さえる。`/plugin` で無効化したり、読み込む指示ファイルを選べる
- 同じ日の整理（[1019\_02\_claude-md-12rules.md](1019_02_claude-md-12rules.html)）で、「必ず守らせたいことは、CLAUDE.md ではなくフックで強制する」と書いた。mod の `tool.call`／`tool.check` は、その手段の1つ（コードで拒否できる）。ただし、設定のフックや権限ルールで足りるなら、そちらが簡単で、統制もしやすい
- 1018\_03\_ai\_agent\_risk.md の「連携ツール・拡張機能からの攻撃波及」と同じ論点。mod は、**拡張機能の中でも、最も権限の強い部類**として扱う
- **未確認・今後の課題**: 実際に mod を作成して動かす（公式サンプルの `blast-radius` を使い、`validate` の出力を確認する）、VS Code 拡張・Desktop での描画の違い、プラグインのインストールのスコープの詳細、`sec-default` のソースの読解

## 15. 付録: 「AI による概要」の検証

検索結果に表示された、AI による概要（出典不明）を、公式ドキュメントと突き合わせた。**大筋は正しいが、安全面と環境に関する重要な点が抜けており、細部に不正確な点がある。**

### 15.1 記述ごとの確認

| 記述 | 結果 | 補足 |
| --- | --- | --- |
| 2026年10月1日に Anthropic が発表した公式機能 | 確認 | Anthropic の発表記事（2026-10-01） |
| JavaScript／TypeScript で、動作と UI を拡張できる | 確認 |  |
| UI: 入力欄の上のバナー、会話の横のペイン、ボタン、通知を描ける | 確認 | 通知は `$.ui.toast`。描く場所は、`AbovePrompt`（帯）、`Pane`、スピナー、ツール行など。**VS Code 拡張でも描ける**（拡張 2.1.299 以降）が、概要は「ターミナルやデスクトップアプリ」とだけ書く |
| イベントを観察、書き換え、代行できる。内容の書き換え、処理のブロック、mod 自身の応答 | 確認 | 公式の言い方は「観察（observe）、書き換え（rewrite）、答える（answer）」。ブロックは `{ deny: '理由' }` を返す形 |
| 独自の `/コマンド` を追加でき、通常の Claude のターンを待たずに即時実行される | **概ね正しいが条件つき** | `command.run` のフックが関数を直接実行し、Claude のターンを使わない。**Claude の作業中にも実行させるには、登録時に `immediate: true` が要る**。返したテキストは、記録に出力され、**Claude も読む**（何も出したくなければ `{}` を返す） |
| Skills は Markdown で、作業手順やナレッジを指示するプロンプト集 | 確認 | `SKILL.md` |
| Settings Hooks は、シェルコマンドと HTTP リクエスト | **一部不足** | 公式では、**コマンド、HTTP、プロンプト、エージェント**の4種類 |
| MCP は、外部のシステムや API と接続してツールを増やす | 確認 |  |
| Mods はプロセス内部で動き、UI 描画・書き換え・代行ができる | 確認 | Claude Code 自身のプロセス内（インストール済みの mod は、共有のワーカースレッド）で動く |
| 動作要件: CLI は v2.1.287 以降で既定で有効 | 確認 | Desktop アプリは v2.1.286 以降。環境変数 `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS` は無視される |
| サンドボックスされず、利用者と同じ権限で動く（ファイル、プロセス、API キー） | 確認 | **さらに、サンドボックスを有効にしても、mod が起動したプロセスは、その外で動く**。権限の確認の前に、**ツール呼び出しを承認できる**（概要にはない） |
| 導入前に `claude plugin validate <パス>` で静的解析する | 確認（ただし限界あり） | 出力の `hooks:`（処理するイベント）と `calls:`（呼ぶ mods API）で、何に触れるかが分かる。**動作の安全性の保証ではない**。mods API を読めない書き方の mod は、読み込みが拒否される |

### 15.2 概要に抜けている重要な点

| 項目 | 内容 | 本ノートの節 |
| --- | --- | --- |
| 権限の確認を先回りして承認できる | `tool.check` で承認すると、`ask` ルールや、自分の `PreToolUse` フックが止めた呼び出しも通る。**auto モードでは、分類器の確認もなしで実行される** | 9.1 |
| 確認画面は変えられない | 権限の確認画面の見た目と表示内容は、mod が変えられない | 5.3、9.1 |
| 実行環境による違い | `claude -p`、Agent SDK、クラウドセッションでは、フックは動くが、描画は出ない。Desktop の WSL セッションでは、プラグインが使えず、mod は動かない | 7 |
| 組み込みのガードと組織の統制 | `sec-default`、`allowManagedModsOnly`、`disableSideloadFlags` など。個人の Pro／Max では、ガードは読み込まれない | 10 |
| 組み込みの mod と公式サンプル | `AGENTS.md` の読み込み、`/diff` も mod。`blast-radius`、`token-weather`、`replay-theater` が公式サンプル（サポートなし） | 8 |
| 作り方 | Claude に頼んで作らせる（`plugin-authoring`）、ホットリロード、残すには外へコピー | 6 |
| 止め方 | `--safe-mode`、`disableAllHooks`（設定フックも止まる）、`/plugin` での無効化 | 6.5 |
| 信頼確認 | 信頼していないディレクトリでは、確認に答えるまで mod は読み込まれない | 9.1 |

### 15.3 正確さを保った短い概要（そのまま使える形）

> Claude Code の mods は、Anthropic が2026年10月1日に発表した、Claude Code の内側で動く JavaScript／TypeScript のイベントハンドラ（プラグイン）。ツール呼び出し、プロンプト、ターンなどのイベントを、観察、書き換え、または自分で答えることができ、パネル、プロンプト上の帯、ボタン、通知を描け、独自の `/コマンド` も追加できる。設定のフック（コマンド、HTTP、プロンプト、エージェント）、スキル、MCP と違い、画面を描けて、イベントに割り込める。CLI は v2.1.287 以降（Desktop は v2.1.286 以降）で既定で有効。**サンドボックスの外で、利用者の権限のまま動き**、API キーの読み取りや、権限の確認の前のツール呼び出しの承認までできるため、信頼できる提供元のものだけを入れ、導入前に `claude plugin validate` で、処理するイベントと呼ぶ API を確認する。

## 参考リンク

- Mods overview: <https://code.claude.com/docs/en/plugins/mods/overview>
- Create a mod: <https://code.claude.com/docs/en/plugins/mods/create>
- React to events: <https://code.claude.com/docs/en/plugins/mods/events>
- Use the mods API: <https://code.claude.com/docs/en/plugins/mods/api>
- Mods reference: <https://code.claude.com/docs/en/plugins/mods/reference>
- Manage mods for your organization: <https://code.claude.com/docs/en/plugins/mods/admin>
- Troubleshoot a mod: <https://code.claude.com/docs/en/plugins/mods/troubleshoot>
- 公式サンプル（`token-weather`、`blast-radius`、`replay-theater`）: <https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods>
- 組み込みの mod のソース（`diff`、`agents-md`、`sec-default`、`telemetry`）: <https://github.com/anthropics/claude-code/tree/main/mods>
- Anthropic「Customize Claude Code with mods」（2026-10-01）: <https://claude.com/resources/articles/claude-code-mods>
- claudecodemods.dev（独立サイト）: <https://claudecodemods.dev>
- Zenn「完全版 Claude Mods 入門」（nogu、2026-10-02）: <https://zenn.dev/nogu66/articles/claude-mods-complete-guide>
