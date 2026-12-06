# Claude Code Best Practices: 12 Patterns Agentic Engineers Use

> 原本：同じフォルダの `1017_12-patterns_verify.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 出典: Level Up Coding（Medium）/ huizhou92, 2026-04-15, 約9分
- URL: 記事の元URLは変換ファイルに記録がないため不明（取れなかった）
- 原文ファイル: 削除済み（2026-10-17。要約は本ノートの1章）
- 検証日: 2026-10-17（リポジトリ・公式ドキュメントの状態はこの時点のもの）

---

## 1. 要約

### 前提となる主張

著者は「Claude が誤ったブランチを消した」経験から、自分の使い方（毎回プロンプトで規則を述べ直し、権限を1件ずつ承認する）が問題だったと気づいたと述べる。その言語化を与えたのが `shanraisshan/claude-code-best-practice` で、記事はこれを次のように紹介する。

- 2026年3月に GitHub Trending の Day #1 になった
- 副題は "from vibe coding to agentic engineering"
- 11カテゴリ・69のTipsをまとめ、Claude Code を作った Boris Cherny の意見を含む
- 著者はそこから「実際に自分の働き方を変えた12パターン」を抽出した

結論は「規則はプロンプトでなく設定ファイルに置く。道具は同じで使い方が違うだけ」。

### 12パターンの要約

| # | 見出し | 主張・推奨手順 | コマンド・数値 |
| --- | --- | --- | --- |
| 1 | CLAUDE.md が逆効果になる | 500行のCLAUDE.mdは後半が無視される。「60行が最適、200行が上限」。`<important if=...>` で該当時だけ規則を見せる。サブディレクトリごとにCLAUDE.mdを置く | `<important if="language=go">`、ルート約30行 |
| 2 | チャット窓として扱わない | `.claude/` の `commands/` `agents/` `skills/` に設定を寄せる。読み取り専用のreviewerエージェントを作れば「変更しないで」と毎回書かなくてよい | `.claude/agents/reviewer.md`（Readのみ） |
| 3 | コンテキストは資源 | スキルは既定でメインのコンテキストを共有する。frontmatterの1行で隔離サブエージェントで実行できる | `context: fork` |
| 4 | フックはエージェントループの外で動く | トークンを消費せず、タスクも中断しない。gofmt自動実行、`/careful` による破壊的操作の確認 | `PreToolUse` `PostToolUse` `Stop` |
| 5 | 権限プロンプト84%減 | サンドボックスで爆発半径を限定し、承認の閾値を下げる | `/sandbox`、84% |
| 6 | 「常時数十のClaude」 | worktree＋tmuxで独立した複数インスタンスを並列実行する（Boris の発言として紹介） | `claude -w` |
| 7 | ultrathink は飾りでない | 語を入れると高努力の推論モードに入る。サービス分割設計で2つの見落とし制約が出たという体験談 | `ultrathink` |
| 8 | CIにできないローカル自動化 | 定期的にレビューを回す。作業中の文脈を持つのでCIと違う。週末も回しっぱなしにした | `/loop 30m /code-review`、間隔「最大1h」、期間「最大3日」 |
| 9 | 作業中の割り込み質問 | タスクを止めずに質問を投げる。「質問をキューに入れ、自然な切れ目で答える」と説明 | `/btw` |
| 10 | Gotchas節がスキルの核 | Thariq の言葉として「スキルで最も情報量が多いのはGotchas節」。失敗のたびに追記する | （引用） |
| 11 | 「完了」を本当の完了にする | Stopフックで検証スクリプトを走らせ、失敗ならタスクが差し戻され合格まで続行する | `Stop` フック |
| 12 | SDK呼び出しが10倍速 | 文脈探索（CLAUDE.md・設定の読み込み）を飛ばす。300ファイル並列の日次解析が40分から18分 | `--bare`、最大10倍 |

### 引用元として挙がるもの

- リポジトリ: `shanraisshan/claude-code-best-practice`（「69 tips」）
- Boris Cherny の発言: 「Dozens of Claudes running at all times」（パターン6）。参考文献に X の投稿2件（tweet 1・tweet 2）
- Thariq の発言: Gotchas節（パターン10）
- 公式ドキュメント: `code.claude.com/docs`

---

## 2. 検証結果

GitHub API、raw.githubusercontent.com、`code.claude.com/docs/en/*.md`、Anthropic のエンジニアリングブログで確認した。コードの取得・実行はしていない（curl での閲覧のみ）。

### 2.1 事実確認（○＝裏が取れた / △＝一部のみ / ×＝合わない / －＝取れなかった）

| 検証項目 | 結果 | 根拠 |
| --- | --- | --- |
| `shanraisshan/claude-code-best-practice` の実在 | ○ | GitHub API。MIT、作成 2025-10-31、説明は "from vibe coding to agentic engineering - practice makes claude perfect"。star 67,659、最終 push 2026-10-17（確認日時点） |
| 「GitHub Trending #1」 | △ | README に「Trending on Github in March 2026」の画像と "GitHub Trending #1 Repository Of The Day" のバッジがある。ただし自己掲示で、Trending の履歴そのものは確認していない |
| 「69 Tips」 | ○（記事公開日時点） | 記事公開日のコミット（8ebcacc0, 2026-04-15）の README に `TIPS AND TRICKS (69)` の見出し。現在は `(83)` に増えている |
| 「11カテゴリ」 | △ | 同コミットのカテゴリ見出しは anchor ベースで13個。数え方で変わるため「11」は確認できず |
| Boris Cherny の関与 | ○ | README の Tips の出典欄に Boris の投稿へのリンクが多数あり、`tips/claude-boris-*.md` が6本ある。ただし README の説明は「Boris のTips集」であり、「Boris が本リポジトリに入力した」わけではない（リポジトリ作者は shanraisshan） |
| パターン1: 200行 | ○ | 公式 memory ドキュメント「target under 200 lines per CLAUDE.md file」。長いと文脈を消費し遵守率が下がる、とも書かれる |
| パターン1: 「60行が最適」 | × | 出所は HumanLayer のブログで、同社のルートCLAUDE.mdが「60行未満」という事例。同ブログ自体は「300行未満が一般的な合意」と書く。「最適」の根拠にならない。README も「まだ100%保証ではない」と注記 |
| パターン1: `<important if>` | △ | 出所は hlyr.dev のブログ。実在するが、条件は自然言語（例 `you are writing or modifying tests`）。公式機能でなくプロンプト上の慣習 |
| パターン1: 「Go以外では存在しない」 | × | 下記 2.2 ① |
| パターン2: ツール制限エージェント | ○ | 公式 sub-agents に `tools: Read, Grep, Glob` の例と frontmatter の `tools` / `disallowedTools`。`commands/` はスキルに統合済みと公式の記述（`commands` ページはスキルへの導線） |
| パターン3: `context: fork` | ○ | 公式 skills の frontmatter 表に `context: fork`（forked subagent で実行）、`agent`、`background` がある。README の Tips 出典は Lydia Hallie |
| パターン4: PreToolUse/PostToolUse/Stop | ○ | 公式 hooks にイベント一覧あり。Stop は「Claude が応答を終えるとき」で、ブロックすると会話が続行される |
| パターン4: 「トークンを消費しない」 | △ | コマンドフック自体はモデルの外で動く。ただしフックの出力が `additionalContext` やブロック理由としてモデルに返ることがあり、その分は文脈に入る。HTTP・プロンプト・サブエージェント型のフックはモデル呼び出しを伴う |
| パターン4: `/careful` | △ | Thariq のスキル記事（`tips/claude-thariq-tips-17-mar-26.md`）に「`/careful` — rm -rf, DROP TABLE, force-push, kubectl delete を PreToolUse で阻止」とある。これは**スキル内のオンデマンドフックの例**で、Claude Code の組み込みコマンドではない |
| パターン5: 84% | ○（出所は限定付き） | Anthropic のエンジニアリングブログ「Claude Code sandboxing」に「In our internal usage, we've found that sandboxing safely reduces permission prompts by 84%」。**社内利用での値**で、一般のユーザーに保証される値ではない |
| パターン6: 「Dozens of Claudes」 | △ | README が参照する `tips/claude-boris-15-tips-30-mar-26.md` に「Boris has dozens of Claudes running at all times」の記述。これは**リポジトリ側による Boris のツイートの要約**で、投稿本体は x.com が JS 描画のため本稿では確認できなかった |
| パターン6: `claude -w` | ○ | 公式 worktrees / cli-reference に `--worktree`（`-w`）。`.claude/worktrees/<name>` に作成。`--tmux` オプションもある |
| パターン7: ultrathink | △ | 公式 model-config に「プロンプトに ultrathink を含めると、そのターンに深い推論を要求する」。ただし**API へ送る effort レベルは変わらず、文脈内の指示が追加されるだけ**と明記。記事の「推論モードに入る／拡張思考のトリガー」とはやや違う |
| パターン8: `/loop` | △ | 公式 scheduled-tasks に `/loop` あり。期限は**7日で自動失効**（記事執筆時のREADMEは3日）。「間隔は最大1h」は公式にない。1時間は**クラウド実行（Routines）の最小間隔**で、`/loop` の最小は1分 |
| パターン9: `/btw` | △ | 公式 interactive-mode に `/btw` あり。ただし挙動は「会話履歴に追加せずに横道の質問をする。実行中でも使え、メインのターンを中断しない」。記事の「質問をキューに入れ、切れ目で答える」ではなく、別処理で即答する |
| パターン10: Gotchas | ○ | `tips/claude-thariq-tips-17-mar-26.md` の Tip 2「The highest-signal content in any skill is the Gotchas section」。引用は正確 |
| パターン11: Stop フック | △ | Stopフックでブロックすれば Claude は止まらず続行する（公式 hooks）。ただし「タスクの状態がロールバックする」仕組みはない。無限ループ防止の `stop_hook_active` も考慮が要る |
| パターン12: `--bare` | ○ | 公式 headless / cli-reference に `--bare`（hooks・skills・MCP・CLAUDE.md などの自動探索を飛ばす）。Boris の15 tips（2026-03-30）に「up to 10x faster startup」。公式は `-p` / スクリプト用途で推奨し、将来 `-p` の既定にすると記載 |
| パターン12: 40分→18分 | － | 著者の自社環境の体験談。第三者の検証なし |
| パターン9・12 のTipがREADMEにあるか | △ | 記事公開日のREADMEのTips表に `/btw`・`--bare` は見当たらない（`tips/` 配下の Boris 記事に存在）。「69 Tips から抽出」という説明は厳密には合わない |

### 2.2 誤り・誇張・注意点（要修正）

**① 「`<important if="language=go">` で Python 作業中は該当ブロックが Claude に存在しない」は誤り（最も重要）**

- この記法は hlyr.dev ブログの提案で、タグ内の条件を**モデルが読んで解釈する**ものにすぎない。ファイル全体はコンテキストに読み込まれるため、トークン削減にもならない。`language=go` のような属性を評価する機構は確認できなかった。
- 同ブログ自体が「条件は具体的にせよ。`you are writing code` のような条件は意味を失う」と注意している。
- 本当にコンテキストへ載せない手段は公式の**パスごとのルール**（`.claude/rules/*.md` の `paths:` frontmatter）やサブディレクトリのCLAUDE.md。記事はこちらを使えば正確だった。

**② 「60行が最適」は事例の誤読**

- 公式は「200行未満を目標」。60行は HumanLayer 社のルートファイルの実測で、最適値とする根拠はない。「500行だと後半が無視された」は著者の体験談として扱う。

**③ 「エージェントの設定が制約を強制する」は条件付き**

- `tools` を省略すると全ツールを継承する（公式）。許可リストは書き忘れが事故になる。また指示の文言（「変更しない」）が不要になるのは、ツール制限が正しく効いている場合に限る。CLAUDE.md の記述は100%の遵守を保証しないが、権限設定も例外経路（後述）がある。

**④ `/btw`・`/loop`・ultrathink の説明が公式の記述とずれる**

- `/btw`: キューイングではなく、履歴に残さない即答の横道質問（2.1参照）。
- `/loop`: 「間隔は最大1h」は誤り。期間は現在7日（記事公開時は3日）で、**バージョンにより変わる**。週末放置の `/loop` は、権限プロンプトなしで自律実行する設定（クラウド）または同一セッション継承の権限で動く点が危険（3節）。
- ultrathink: 実装は文脈内の指示の追加であり、モデルやAPIの effort 設定を切り替えるものではない。設計相談での「2つの制約が出た」は1件の体験談で、再現性は示されていない。

**⑤ 数値の出所**

- 84%: Anthropic 社内利用の値（正確）。ただし**サンドボックス内で承認が自動化される**ことと引き換えに、サンドボックス外への再試行（unsandboxed retry）や `excludedCommands` が逃げ道になる。公式も「サンドボックスは完全な隔離境界ではない」と注意する。記事は「トレードオフがある」とだけ書き、具体を示さない。
- 10倍・40分→18分: 10倍は Boris の「up to」の値。18分は自社環境の自己申告。
- 「トークン消費ゼロ」（フック）: 2.1参照。出力が文脈に入る経路が存在する。

**⑥ 出典の扱いが粗い**

- 「69 Tips から抽出」と言いながら、パターン9（`/btw`）・12（`--bare`）は README の Tips 表ではなく Boris の別記事由来、パターン4の `/careful` は Thariq のスキル記事由来、パターン1の `<important if>` と 60行は外部ブログ由来。リポジトリは**他者の発言・記事へのリンク集**であり、一次情報は各リンク先にある。
- 「Boris Cherny の意見を含む」は、Boris 本人が本リポジトリや記事に寄稿したという意味ではない。リポジトリが彼の公開投稿を集めている、が正しい。
- 記事は `x.com` の投稿へのリンクを参考文献に挙げるだけで、本文中の発言と投稿の対応を示していない。本稿でも投稿本体は確認できていない。

**⑦ 体験談が一般則として書かれている**

- 「500行で後半が無視された」「ultrathink で結論が変わった」「週末の `/loop`」「40分→18分」は、いずれも単一環境の観察で、条件・再現手順がない。
- 数値の根拠となる比較条件（モデル、ファイル数、並列度）が書かれていない。

**⑧ 記事全体に欠けている観点: セキュリティとコスト**

- フック（任意のシェルを実行）、`/sandbox` の例外、無人の `/loop`、`--bare`（フックや権限設定を読まない）、スキルの導入のいずれもリスクの記述がない。
- 並列エージェント（パターン6）や `/loop` は使用量（トークン・レート制限）が比例して増える。記事はコスト面に触れない。

### 2.3 リポジトリの規模（2026-10-17 時点、GitHub API）

| リポジトリ | star | 最終 push | 備考 |
| --- | --- | --- | --- |
| shanraisshan/claude-code-best-practice | 67,659 | 2026-10-17 | MIT。Tips は69件（記事公開日）から83件（現在）へ増加 |

---

## 3. 総合評価

- **方向性は妥当。** 「規則は設定に置く」「ツール制限・フック・worktree・検証」は公式ドキュメントとも整合する。リポジトリも実在し、活発に更新されている。
- **機能の細部は不正確。** `<important if>` の効果、`/btw`・`/loop`・ultrathink の仕様、「60行が最適」は公式の記述と合わない。記事の記述をそのまま設定に写さず、必ず公式ドキュメントで確認すること。
- **出典の信頼性は中程度。** 引用の核（Gotchas、84%、`--bare` の10倍、200行）はそれぞれ一次情報に行き着くが、「69 Tips から抽出」「Boris の意見を含む」は誇張気味。Boris 本人の投稿は本稿では未確認。
- **欠落: セキュリティ、コスト、バージョン依存。** 12パターンの多くは Claude Code のバージョンで挙動が変わる（`/loop` の期限が3日から7日へ、など）。

### 採用するなら

| 順 | パターン | 条件・副作用 |
| --- | --- | --- |
| 1 | 1（CLAUDE.md を200行以内に）＋ `paths:` のルール分割 | 低コスト。`<important if>` は効果が保証されないので、分割は公式の `paths:` に頼る |
| 2 | 3（`context: fork`）、2（読み取り専用エージェント） | `tools` の許可リストを明示。省略すると全ツール継承。隔離で結果の詳細が失われるため、返却形式を決める |
| 3 | 11（Stopフックの検証） | 検証スクリプトは自分で書き、`stop_hook_active` で無限ループを避ける。テスト実行の時間とトークンが毎ターン増える |
| 4 | 4（PostToolUse の整形、破壊的操作のブロック） | フックは**あなたの権限で任意のシェルを実行**する。他人のリポジトリの `.claude/settings.json` のフックは読んでから信頼する |
| 5 | 5（`/sandbox`） | 84%は社内値。ネットワーク許可ホストと `excludedCommands` を最小にし、unsandboxed retry を自動承認しない |
| 6 | 6（`-w`）、12（`--bare`） | 並列数に比例して使用量が増える。`--bare` はフック・CLAUDE.md を読まないので、CI専用にし、必要な設定は明示する |
| 後回し | 8（`/loop`）、7（ultrathink）、9（`/btw`） | 無人実行は権限を絞ってから。7日で失効する前提 |

### セキュリティ上の注意

- 外部リポジトリ・記事のフックやスキルは**未検証の命令**として扱う。導入前に全文を読む（AGENTS.md の「外部スキルの取り扱い」に従う）。
- `bypassPermissions` や `--dangerously-skip-permissions` を使う代わりに、`/permissions` のワイルドカード規則（例 `Bash(npm run *)`）や sandbox を使う、という README の推奨は妥当。ただし**複合コマンドは規則をすり抜けうる**ので、許可は狭く書く。
- `claude -p` はワークスペースの信頼確認なしにフックを実行する。未信頼のリポジトリで `claude -p --worktree` 等を使うときは `--bare` を併用するか内容を事前確認する（公式 headless の注意）。

---

## 参考リンク

- 記事本体: 元URLは不明（Level Up Coding / huizhou92, 2026-04-15）
- [shanraisshan/claude-code-best-practice](https://github.com/shanraisshan/claude-code-best-practice)（確認コミット 8ebcacc0 / 現行 main）
- [tips/claude-boris-15-tips-30-mar-26.md](https://github.com/shanraisshan/claude-code-best-practice/blob/main/tips/claude-boris-15-tips-30-mar-26.md)（`/btw`、worktree、`--bare`）
- [tips/claude-thariq-tips-17-mar-26.md](https://github.com/shanraisshan/claude-code-best-practice/blob/main/tips/claude-thariq-tips-17-mar-26.md)（Gotchas、`/careful`）
- [Claude Code docs: memory](https://code.claude.com/docs/en/memory) / [skills](https://code.claude.com/docs/en/skills) / [sub-agents](https://code.claude.com/docs/en/sub-agents) / [hooks](https://code.claude.com/docs/en/hooks) / [sandboxing](https://code.claude.com/docs/en/sandboxing) / [worktrees](https://code.claude.com/docs/en/worktrees) / [scheduled-tasks](https://code.claude.com/docs/en/scheduled-tasks) / [headless](https://code.claude.com/docs/en/headless) / [interactive-mode](https://code.claude.com/docs/en/interactive-mode) / [model-config](https://code.claude.com/docs/en/model-config)
- [Anthropic Engineering: Claude Code sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)（84%）
- [HumanLayer: Writing a good CLAUDE.md](https://www.humanlayer.dev/blog/writing-a-good-claude-md)（60行・300行）
- [HumanLayer: Stop Claude from ignoring your CLAUDE.md](https://www.hlyr.dev/blog/stop-claude-from-ignoring-your-claude-md)（`<important if>`）
