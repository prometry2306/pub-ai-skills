# Claude Code の 15 コマンド：X 投稿の主張を、公式ドキュメントで検証する

> 原本：同じフォルダの `index.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 出典：X の投稿（@robiartec「rob.」、スペイン語）。2026-11-13 公開。取得時点の反応は、いいね 971、リポスト 93、返信 29、表示 45,145
- URL：<https://x.com/robiartec/status/2121273917361045877>
- 投稿の主張：「Opus 5.5 を、もっと活用するために、Anthropic の公式コマンド 15 個を覚えよう」。各コマンドに、一行の説明と、公式ドキュメントへのリンクがある
- 検証日：2026-11-14（公式ドキュメントの状態は、この時点のもの）
- 検証の方法：投稿が挙げた公式ドキュメント 13 ページ（`/commands` ページは 3 コマンドで共用）を、すべて取得して読み、投稿の一行説明と突き合わせた
- 読んでいないもの：投稿に添付された動画 1 本、返信 29 件

## 1. 要約

### 1.1 投稿の主張

投稿は、「タスクを減らす → 並列のエージェント → 速い反復」という流れで、15 個のコマンドを紹介している。最後に、「まず、`/plan` → `/goal` → `/simplify` から始める」と勧める。

（図は省略：15 Claude Code commands と題した一覧図。BUILD（goal、batch、subtask、deep-research、design）、CONTEXT（plan、memory、compact、branch、rewind）、CONTINUE（mcp、loop、schedule、simplify、remote-control）の 3 列に、15 個のコマンドが、アイコンと一行の説明つきで並んでいる。）

図：15 コマンドの全体図。BUILD（作る）、CONTEXT（文脈を扱う）、CONTINUE（続ける）の 3 つに分かれている。出典：X の投稿に関連する図（作者は未確認）。

図は、15 個を、次の 3 つに分けています。この分類は、図の作者によるもので、公式ドキュメントの分類ではありません。

| 分類 | 意味 | コマンド |
| --- | --- | --- |
| BUILD | 作る：目標を決め、並列に進め、調べ、設計する | `/goal`、`/batch`、`/subtask`、`/deep-research`、`/design` |
| CONTEXT | 文脈を扱う：計画し、記憶し、圧縮し、分岐し、戻す | `/plan`、`/memory`、`/compact`、`/branch`、`/rewind` |
| CONTINUE | 続ける：道具をつなぎ、繰り返し、予約し、整理し、手元から離れて続ける | `/mcp`、`/loop`、`/schedule`、`/simplify`、`/remote-control` |

| # | コマンド | 投稿の一行説明（日本語訳） |
| --- | --- | --- |
| 01 | `/goal` | 定義した目標に達するまで、作業を続ける |
| 02 | `/batch` | 大きな変更を、並列のエージェントに分担させる |
| 03 | `/subtask` | 現在の文脈を引き継いで、委任する |
| 04 | `/deep-research` | 出典つきの調査を行う |
| 05 | `/design` | 編集できるアートボードを作る |
| 06 | `/plan` | コードを変える前に、計画を確認する |
| 07 | `/memory` | プロジェクトの指示を管理する |
| 08 | `/compact` | 重要な決定を中心に、文脈を圧縮する |
| 09 | `/branch` | 別の会話の枝を探索する |
| 10 | `/rewind` | 保存したチェックポイントに戻す |
| 11 | `/mcp` | 接続したツールを管理する |
| 12 | `/loop` | 有効なセッションの中で、確認を繰り返す |
| 13 | `/schedule` | 定期的なタスクを、クラウドで自動化する |
| 14 | `/simplify` | 並列のレビュアーで、コードを整理する |
| 15 | `/remote-control` | ローカルのセッションを、スマホから続ける |

### 1.2 検証の結論

- **15 個すべてが、公式ドキュメントに実在する。** 名前の違うものはない。「公式コマンド」という呼び方は、事実として正しい。
- **投稿の一行説明は、概ね正しい。** ただし、前提条件、対象プラン、動作の例外が、一行では伝わらないものが多い（第 2.2 節）。
- **「コマンド」の種類が混ざっている。** 15 個のうち、`/batch`、`/design`、`/loop`、`/simplify` は、組み込みの Skill、`/deep-research` は Workflow とされている。有効化の条件や、トークンの使い方が、通常のコマンドとは異なる。

## 2. 検証結果

### 2.1 事実確認（裏が取れたもの）

判定の凡例：**合**＝ドキュメントと合っている、**概**＝概ね合っている（差分あり）。

| # | コマンド | 判定 | ドキュメントによる説明と、確認できた点 |
| --- | --- | --- | --- |
| 01 | `/goal` | 概 | 完了条件を設定すると、ターンごとに判定し、未達なら自動で次のターンに進む。構文は `/goal [condition|clear]`。`/goal clear` で解除。条件は 4,000 文字まで。「20 ターンで止める」のようなターン数の条件も書ける。非対話は `claude -p "/goal ..."` |
| 02 | `/batch` | 合 | `/batch <instruction>`（Skill）。コードベースを調べ、5〜30 の独立した単位に分け、計画を提示する。承認後、単位ごとに worktree 内のサブエージェントを起動し、実装・テスト・PR まで進める。例：`/batch migrate src/ from JavaScript to TypeScript` |
| 03 | `/subtask` | 合 | `/subtask <task>`。システムプロンプト、ツール、モデル、履歴を含む、現在の会話全体を引き継いだサブエージェントを起動する。結果だけが、元の会話に戻る。同じプロンプトキャッシュを共有するため、同じ文脈が要るタスクでは、新規のサブエージェントより低コスト |
| 04 | `/deep-research` | 合 | `/deep-research <question>`（Workflow）。複数の観点で Web 検索を並列に行い、取得した出典を相互に照合し、各主張を投票で評価して、出典つきの報告書にする。照合で残らなかった主張は除外される。バックグラウンドで動き、`/workflows` で進捗を見る |
| 05 | `/design` | 概 | `/design [brief]`（Skill）。UI のモック、画面フロー、ランディングページ、ポスターを、1 つのキャンバス上のアートボードとして作り、Claude Design の artifact として公開する。編集はデスクトップのブラウザで行い、自動保存される。PNG／PDF に書き出せる |
| 06 | `/plan` | 概 | `/plan [description]`。説明を渡すと、その作業をプランモードで始める。`Shift+Tab` でも入れる。ファイルは読むが、ソースは編集せず、計画を書く。承認の選択肢は 3 つ（自動モードで進める／編集を手動で承認／計画を続ける） |
| 07 | `/memory` | 概 | CLAUDE.md の編集、自動メモリの有効・無効の切り替え、自動メモリの項目の表示。切り替えは、`~/.claude/settings.json` の `autoMemoryEnabled` に保存される |
| 08 | `/compact` | 概 | `/compact [instructions]`。ここまでの会話を要約して、文脈に空きを作る。要約の焦点を、任意の指示で渡せる。例：`/compact focus on the auth bug fix` |
| 09 | `/branch` | 合 | `/branch [name]`。現在の会話を、この時点で分岐させ、新しい枝に切り替える。元の会話には `/resume` で戻れる |
| 10 | `/rewind` | 概 | 別名 `/undo`。入力欄が空のときの Esc 2 回でも開く。コードと会話、またはその一方を、選んだプロンプトの時点まで戻す。会話の一部を要約することもできる |
| 11 | `/mcp` | 概 | MCP サーバーの接続状態の確認と、接続・再接続・有効／無効・OAuth 認証を管理する。引数なしで一覧、`reconnect (<server>|all)`、`enable`、`disable [<server>|all]` |
| 12 | `/loop` | 合 | `/loop [interval] [prompt]`（Skill。別名 `/proactive`）。セッションが開いている間、プロンプトを繰り返す。例：`/loop 5m check the deploy`。間隔を省くと、Claude が 1 分〜1 時間の範囲で決める。単位は s／m／h／d |
| 13 | `/schedule` | 合 | クラウドで動くスケジュールタスクを、対話で作成・管理する（別名 `/routines`）。`/schedule daily PR review at 9am`、`list`、`update`、`run`。PC を閉じていても動く |
| 14 | `/simplify` | 合 | `/simplify [target]`（Skill）。変更したコードの整理の候補を見つけ、修正まで適用する。4 つのレビューエージェントが並列で、既存ヘルパーの再利用、簡素化、効率、抽象化の適切さを見る |
| 15 | `/remote-control` | 合 | 別名 `/rc`。ローカルのセッションを、claude.ai/code や Claude アプリ（iOS／Android）から続けられるようにする。実行は自分のマシンのままで、ファイル・MCP・ツールも手元のものを使う |

### 2.2 投稿の一行説明で、抜けている点・注意点

1. **`/goal`：終わり方が、「達成」だけではない。** 条件が「不可能」と判定された場合、修正が必要なエラーが出た場合、`/goal clear` で止めた場合も終わる。達成の判定は、作業をした Claude とは別のモデルが行い、そのモデルはツールを呼ばず、ファイルも読まない（Claude の出力に出た内容だけで判定する）。セッションごとに 1 つで、新しい goal は古いものを置き換える。無人で動かすには、auto mode が要る（goal は権限モードを変えない）。
2. **`/plan`：編集が止まるのは、承認までとは限らない。** 対話型ターミナルで、バイパス許可が使える場合は、承認なしに編集が実行される。投稿の「変える前に確認する」は、既定の設定での動作として読む必要がある。
3. **`/compact`：「重要な決定を中心に」という限定は、ドキュメントにない。** 要約の焦点は、利用者が指示で自由に決める。圧縮後も残るものは、システムプロンプト、プロジェクト直下の CLAUDE.md、自動メモリ、プランモードで書いた計画、最近編集したファイル（最大 5 件）など。
4. **`/memory`：「プロジェクトの指示」だけではない。** CLAUDE.md に加えて、自動メモリの管理も含む。
5. **`/rewind`：チェックポイントは、手動で「保存」するものではない。** プロンプトごとに、自動で作られる。直近 100 件を保持し、約 30 日で削除される。**戻せないもの**：Claude のファイル編集ツールの後に、Bash で行った変更、サブエージェントの編集、セッションの外での変更。ドキュメントは、Git などのバージョン管理の代わりにならないと明記している。
6. **`/mcp`：管理の対象は、「ツール」ではなく、「MCP サーバーの接続と認証」。**
7. **`/design`：使える環境が限られる。** Claude Code v2.1.265 以降が要る。Anthropic API では使えるが、Bedrock、Google Cloud Agent Platform、Microsoft Foundry、Claude Platform on AWS では、artifact が使えないため、動かない。組織が Design テンプレートを無効にしている場合も動かない。なお、単独の claude.ai/design サイトは、2026 年 12 月 14 日までに終了するとの記載がある。
8. **`/deep-research`：トークンの消費が大きい。** 既定で同時 16 エージェント、1 実行で最大 1,000 エージェント。25 エージェント超、または推定 150 万トークン超で、警告が出る。有料プランと API で使える。Pro プランでは、`/config` の Dynamic workflows で、有効化が要る。WebSearch ツールが使えることが前提。
9. **`/batch`：git リポジトリが要る。** git リポジトリ、または worktree を作る `WorktreeCreate` フックが必要（git リポジトリ以外では、v2.1.281 以降）。計画の承認の工程があり、いきなり実行はしない。
10. **`/schedule`：research preview。** Pro／Max／Ultra／Team／Enterprise で使える。実行は、自分のアカウントの利用量に数えられる。トリガーは、スケジュール、API、GitHub イベントの 3 種類（CLI で作れるのはスケジュールのみ）。「定期的」だけではない。
11. **`/loop`：セッションが開いている間だけ動く。** Claude Code が起動していて、アイドルのときだけ発火する。定期タスクは、7 日で失効する。再開（`--resume`）したとき、固定間隔のタスクは復元されるが、間隔を Claude が決めるタイプは復元されない。
12. **`/remote-control`：始める操作は、マシン側。** 起動は、手元の CLI、Desktop アプリ、VS Code で行う。スマホは、続きの操作の側。claude.ai のサブスクリプションが要る（API キーでは使えない）。Bedrock、Google Cloud Agent Platform、Microsoft Foundry、`api.anthropic.com` 以外の接続先では使えない。ZDR や HIPAA の組織では使えない。会話の転写は、Anthropic のサーバーに保存される。
13. **`/simplify`：バグは探さない。** 正しさのバグは、`/code-review` の役割。

### 2.3 確認できなかったもの

| 項目 | 状況 |
| --- | --- |
| 公式ページの更新日 | どのページにも、「最終更新」の記載がない。機能ごとの版の記載（例：`/goal` の自動リトライは v2.1.269 以降）のみ |
| 一部のページの全文 | `/commands`（約 57,000 文字）、`/sub-agents`（約 117,000 文字）、`/memory`、`/mcp`、`/routines`、`/remote-control` は、長いため、先頭の約 40,000 文字だけが原文で、残りは、取得ツールによる要約だった |
| `/simplify` の行 | `/commands` ページの要約からのみ確認できた。原文での確認は、できていない |
| `/subtask` の詳細 | Fork の節は、要約に基づく（`/subtask` の存在は、`/agents` ページの原文で確認） |
| `/schedule` の対象プラン | 原文で確認。ただし、claude.ai でのサインインが要る点は、要約に基づく |
| 投稿の動画、返信 | 読んでいない |
| 「Opus 5.5」との関係 | 投稿は、Opus 5.5 を使いこなすための 15 個としているが、これらのコマンドが、特定のモデルに依存するかは、ドキュメントからは確認できなかった（コマンドは、モデルの名前を要件としていない） |

## 3. 総合評価

- **紹介としては、信頼できる。** 15 個すべてが実在し、一行説明の方向も合っている。リンクがすべて公式ドキュメントなので、元に当たりやすい。
- **ただし、一行の説明を、そのまま運用に使わない。** 特に、次の 5 つは、前提を確認してから使う。
- `/goal`：無人で動かすなら、auto mode が要る。判定は、出力の内容だけで行われる。
- `/rewind`：Bash の変更は、戻せない。Git の代わりにしない。
- `/deep-research`：トークンの消費が大きい。Pro では有効化が要る。
- `/design`、`/remote-control`：使えるプラン・環境が限られる。
- `/loop`：セッションが開いている間だけ。7 日で失効する。
- **導入の順序（投稿の勧め：`/plan` → `/goal` → `/simplify`）について。** 順序そのものに、ドキュメントの根拠は、ない。ただし、各コマンドの役割とは、整合している（計画 → 目標まで自動で進める → 仕上げの整理）。`/simplify` が、バグを探さない点に、注意が要る（レビューは `/code-review`）。
- **チームで共有するなら、**「公式コマンドの一覧」としてではなく、「前提・制限つき」の表（第 2.1 節と第 2.2 節）として渡すのがよい。

## 参考リンク

- 投稿：<https://x.com/robiartec/status/2121273917361045877>
- `/goal`：<https://code.claude.com/docs/en/goal>
- `/batch`、`/subtask` ほか（エージェント）：<https://code.claude.com/docs/en/agents>
- サブエージェント（Fork）：<https://code.claude.com/docs/en/sub-agents#fork-the-current-conversation>
- ワークフロー（`/deep-research`）：<https://code.claude.com/docs/en/workflows#bundled-workflows>
- コマンド一覧（`/design`、`/branch`、`/simplify` ほか）：<https://code.claude.com/docs/en/commands>
- プランモード（`/plan`）：<https://code.claude.com/docs/en/permission-modes#analyze-before-you-edit-with-plan-mode>
- メモリ（`/memory`）：<https://code.claude.com/docs/en/memory#view-and-edit-with-memory>
- コンテキストウィンドウ（`/compact`）：<https://code.claude.com/docs/en/context-window>
- チェックポイント（`/rewind`）：<https://code.claude.com/docs/en/checkpointing>
- MCP（`/mcp`）：<https://code.claude.com/docs/en/mcp>
- スケジュールタスク（`/loop`）：<https://code.claude.com/docs/en/scheduled-tasks>
- スケジュールタスク（`/schedule`）：<https://code.claude.com/docs/en/routines>
- リモートコントロール：<https://code.claude.com/docs/en/remote-control>
