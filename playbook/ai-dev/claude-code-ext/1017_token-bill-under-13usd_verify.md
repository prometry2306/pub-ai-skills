# 10 Claude Code extensions, skills, and tools that can keep your token bill under $13 a day

> 原本：同じフォルダの `1017_token-bill-under-13usd_verify.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 出典: Medium / Nitin Gavhane, 2026-08-21, 約6分
- URL: 取得時のURLは記録なし（PDFの機械変換のため。著者サイトは <https://nitingavhane.com/>）
- 原文ファイル: 削除済み（2026-10-17。要約は本ノートの1章）
- 検証日: 2026-10-17（リポジトリの状態・star 数はこの時点のもの）

---

## 1. 要約

### 前提となる主張

- Claude Code のトークン費用の大半は「コンテキストの肥大」（肥大した CLAUDE.md、生のターミナル出力、重複したファイル読み込み、長い会話履歴、冗長な応答）に由来する。
- 統制のないセッションは「重い日に 200k〜400k トークン」を消費するとし、出典は「Anthropic のガイダンスと複数のコミュニティ・ベンチマーク」とだけ書く。
- 10項目を組み合わせると、セッションが 300k トークン級から「1日 $13 の目標」に収まる、または Max プランの枠を延ばせると結論する。
- 数値は「READMEや独立ベンチマーク由来であり、保証ではない」と断り書きがある。

### 紹介された10項目

| # | 項目 | 種別 | 記事の主張（効能） | 記事のコマンド |
| --- | --- | --- | --- | --- |
| 1 | codesight | npx CLI | プロジェクトを一度走査して文脈パックを生成。探索読みの 25k〜60k トークンを回避。「9x〜13x の削減」 | `npx codesight`、`--profile claude-code`、`--mcp`、`--wiki`、`--init`、`--hook` |
| 2 | obra/superpowers | プラグイン | ブレスト→計画→TDD→デバッグ等の流れを強制。「統制比較で約 9〜14% のトークン減」。関連タスクで自動発動、`/brainstorm` `/write-plan` `/execute-plan` も使える | `/plugin install superpowers@claude-plugins-official` ほか |
| 3 | cost-mode | スキル | 冗長表現の削除、安いモデルの提案、compact の促し。「混在ワークロードで 30〜60% 削減」 | `/plugin marketplace add Sagargupta16/claude-cost-optimizer`、`/cost-mode [lite\|strict\|off]` |
| 4 | rtk | CLI プロキシ（フック） | git status やテスト実行の出力を要約。「60〜90% 削減」。独立ベンチは「まちまち」と注記 | `curl ... install.sh \| sh`、`brew install rtk`、`rtk init -g` |
| 5 | Headroom | ローカルプロキシ | ツール出力・ログを圧縮。「実ワークロードでセッション全体 40〜50% 減」。圧縮は可逆 | `pip install "headroom-ai[all]"`、`headroom wrap claude` |
| 6 | 段階的スキル | 運用 | CLAUDE.md を痩せさせ（150〜200 行以下）、手順をスキルへ。「20 手順で 1 セッション 10k〜15k トークン回収」 | 追加導入なし |
| 7 | /compact・/clear・/context | 組み込み | 無関係なタスク間で /clear、開始時に /context、離席前に /compact（キャッシュが温かいうちに要約するほうが安い） | 組み込み |
| 8 | サブエージェント | 組み込み | 重い探索を別コンテキストに逃がし、要約だけ戻す | 追加導入なし |
| 9 | コードインテリジェンス・プラグイン | プラグイン | シンボル単位のナビゲーションで探索読みを削減 | `/plugin install typescript-lsp@claude-plugins-official` |
| 10 | モデル・effort の切替 | 組み込み | 定型作業は Haiku や medium effort。「high→medium で出力トークン約 45% 減」。途中切替はキャッシュを壊すので最初に決める | `/model` |

### 読者コメント（記事内・1件）

- 「よくまとまっている」という称賛のみ。技術的な指摘はなし。

---

## 2. 検証結果

GitHub API・npm/PyPI レジストリ・各 README/SKILL.md の生データ・Anthropic 公式ドキュメント（code.claude.com の costs / prompt-caching / commands / skills / sub-agents / model-config / plugins の各ページ）で確認した。外部リポジトリのコードは取得・実行していない（curl での閲覧のみ）。

### 2.1 事実確認（○＝裏が取れた、△＝一部のみ、×＝取れない／食い違い）

| 検証項目 | 結果 | 根拠 |
| --- | --- | --- |
| codesight の実在とコマンド | ○ | npm `codesight` 1.19.0（MIT、repository は Houseofmvps/codesight）。README に `--profile` `--mcp` `--wiki` `--init` `--hook` `--benchmark` の記載あり。記事に挙がる `--profile claude-code` も該当 |
| codesight「9x〜13x」 | △ | README の「スキャンのみ」の倍率は 7.2x〜15.9x の幅。TypeScript/Next.js の大規模例が約 9x。ただし分母の「探索トークン」は実測ではなく、`routes×400 + models×300 + components×250 …` に 1.3 倍の再訪係数を掛けた推定式（README 自身が明記） |
| codesight「25k〜60k の探索を回避」 | △ | README の小規模 SaaS 3 例の「手動探索」は 26,130〜47,450 トークンだが、いずれも推定値 |
| superpowers の実在・インストール | ○ | obra/superpowers、star 300,891、最終 push 2026-10-10、MIT。README に `/plugin install superpowers@claude-plugins-official` と `/plugin marketplace add obra/superpowers-marketplace` → `/plugin install superpowers@superpowers-marketplace` の双方が記載。obra/superpowers-marketplace も実在（star 1,301） |
| superpowers の「自動発動」 | ○ | README に「skills trigger automatically」の記述あり |
| cost-mode の実在とコマンド | ○ | Sagargupta16/claude-cost-optimizer 実在（star 38、最終 push 2026-10-14、MIT）。`skills/cost-mode/SKILL.md` あり。README に記事と同じ `/plugin marketplace add` / `/plugin install cost-mode@claude-cost-optimizer` / `npx skills add` と `/cost-mode` `lite` `strict` `off` の記載 |
| rtk の実在・インストール | ○ | rtk-ai/rtk、star 83,669、最終 push 2026-10-17、Apache-2.0（＋一部 BUSL-1.1）。`install.sh` は raw で HTTP 200。README に `brew install rtk`、`rtk init -g`、`rtk gain`（「ダッシュボードが出ること」）の記載あり |
| rtk の「60〜90%」 | △ | リポジトリ説明文は「60-90% on common dev commands」。ただし README 本文が「bash 出力の削減であり、請求額の削減と同じ割合ではない」と明記（後述 2.2 ③） |
| Headroom の実在・インストール | ○ | headroomlabs-ai/headroom、star 75,550、最終 push 2026-10-17、Apache-2.0。PyPI `headroom-ai` 0.41.0。README に `pip install "headroom-ai[all]"`、`headroom wrap claude`、`headroom mcp install` の記載。可逆圧縮（CCR）と `headroom_retrieve` も README に記載 |
| Headroom「40〜50%」 | △ | README 見出しは「coding agents で 20% 減、JSON で 60〜95% 減」。シナリオ別の自社ベンチは 21% / 30% / 42% / 57%。「40〜50%」はこの幅の内側だが、README の前面に出る数字（20%）より高い側 |
| 段階的スキル（CLAUDE.md を軽くする） | ○ | 公式 costs ページ「Move instructions from CLAUDE.md to skills」。「CLAUDE.md を 200 行未満に」とも明記（記事の 150〜200 行は近似） |
| 「スキルは説明文だけが起動時に載り、本文は必要時に読む」 | ○ | 公式 skills ページ。説明文は 1,536 文字で切り詰められる。なお「1件あたり数十トークン」は公式に数値の記載を確認できず |
| /clear の用途 | ○ | 公式 costs ページ「無関係な作業の切替時に /clear」。/clear 自体はコストゼロとも記載 |
| /context の用途 | ○ | 公式 commands ページ「現在のコンテキスト使用量を可視化」。costs ページも MCP の消費確認に /context を案内 |
| /compact の用途 | △ | コマンド自体は実在。「キャッシュが温かいうちが安い」は公式 prompt-caching ページと整合（温かい間は prefix をキャッシュから読む）。ただし後述 2.2 ⑤ の注意あり |
| サブエージェントの別コンテキスト | ○ | 公式 sub-agents ページ「own context window… returns only the summary」。costs ページにも「verbose operations は subagent へ」とある |
| 記事の「Task tool」表記 | △ | 公式は v2.1.63 で Task ツールを Agent に改名（旧名は別名として有効）。記事の表記は古いが実害は小さい |
| コードインテリジェンス・プラグイン | ○ | 公式 code-intelligence ページ。`typescript-lsp` ほか言語別プラグインが `claude-plugins-official` にあり、言語サーバのバイナリは別途導入が必要（記事の記述どおり）。costs ページに「不要なファイル読みを減らす」旨の記載 |
| モデル／effort の途中切替でキャッシュが壊れる | ○（ただし例外あり） | 公式 prompt-caching ページ「Switching models」で全体の再計算を明記。effort は大半のモデルで同様だが、Opus 5.5 / Sonnet 5.5 / Haiku 5.5 / Fable 5.1（API キーまたはサブスクリプション時）では変更してもキャッシュが保たれる |
| Haiku を単純作業に | ○ | 公式 costs / sub-agents ページ（サブエージェントに `model: haiku` を指定する例）。公式 costs ページの一般的な推奨は「大半は Sonnet、複雑な設計のみ Opus」 |

### 2.2 誤り・誇張・注意点（要修正）

**① 「1日 $13」は Anthropic の平均値であり、これらのツールで達成できる目標値の根拠にはなっていない（最も重要）**

- 公式 costs ページの記載は「企業導入全体で平均 約 $13 / 開発者 / 稼働日、月 $150〜250、90% のユーザーは稼働日あたり $30 未満」。つまり $13 は**ツールを入れない通常利用の平均**。
- 記事はこの平均値を「目標」として借用し、10項目を積むと「$13 に収まる」と結ぶが、記事内に積み上げ（スタック）後の実測は一つもない。claude-cost-optimizer の README 自身が「混在ワークロードの典型的な削減率を公表した者はいない」「複数施策を重ねた合計値には出典がない」と書いている。
- 「重い日に 200k〜400k トークン」「300k トークン級」も出典を特定できなかった（取れなかった）。

**② 各ツールの削減率は、それぞれ「自分の対象部分」にしか効かないのに、全体の削減率のように並べられている**

- cost-optimizer の README の整理では、キャッシュ読み出しはキャッシュ済み入力のみ、ルーティングは Haiku が完遂できるタスクのみ、cost-mode は出力のみに作用する。同 README は、Anthropic の `/usage` 例の配分（出力は請求の約 19%）で出力 40% 削減しても請求は約 8% 減と試算している。
- 記事の「30〜60%」を cost-mode の効能として読むのは誤り。**cost-mode 自身の README が「ベンチマーク未実施」と明記**している。「30-60%」はリポジトリ説明文の宣伝句で、スキル単体の測定値ではない。
- 同 README は Anthropic の測定として「短く答えさせると出力トークン 39% 減、コスト 14% 減」とも引用しており、出力削減がそのままコスト削減にならないことを示している。

**③ rtk と Headroom は「請求額の削減」ではなく「特定の入力の削減」**

- rtk の README は「RTK が減らすのは bash 出力であり、請求を同じ割合で減らすわけではない。入力の一部であり、さらに入力は請求の一部にすぎない」と明記する。トークン数は `bytes / 4` の概算で、割合は信頼できるが絶対数は近似、とも書く。「60〜90%」は実在の宣伝文だが、記事はこれを「コマンド結果に対する削減」とは書いたものの、セッション全体への効き方は示していない。
- Headroom の README も「削減は繰り返しの多いペイロードほど大きく、散文や既に密な出力はほとんど圧縮されない。自分のトラフィックで `headroom savings` を見よ」と書く。記事の「40〜50%」は README の 4 シナリオ（21%〜57%）の中間帯を、セッション全体の削減として一般化したもの。

**④ superpowers の「約 9〜14% のトークン減」は裏が取れなかった**

- README にトークン削減の主張・ベンチはなく、記事が言う「統制比較」の出典も不明。
- 逆に、README の「How it works」は、計画承認後に subagent-driven-development で複数のエージェントが何時間も自律作業するとする。公式 costs ページは「サブエージェントは自分のリクエストを上乗せで送る」と明記しており、**総トークンは増える方向**に働きうる。節約ツールとして紹介するのは筋が悪い（品質・手戻り削減のためのワークフローと位置づけるのが妥当）。
- 記事の `/brainstorm` `/write-plan` `/execute-plan` は、現在の README にも、リポジトリのファイルツリー（`commands/` 相当のパス）にも見当たらない。現行はスキルの自動発動が主で、これらのスラッシュコマンドが今も使えるかは取れなかった。
- フック `hooks/hooks.json` に SessionStart（`startup|clear|compact` で発火、`session-start` スクリプトを同期実行）がある。セッション開始・/clear・/compact のたびに案内文が文脈へ入る構成で、**毎回の固定コストが発生**する（量は未計測）。

**⑤ /compact・/clear・/context の説明は概ね正しいが、「ほぼコストゼロ」は言い過ぎ**

- 記事は「これら3つはほとんどコストがかからない」と書く。公式では /clear と /context は軽いが、`/compact` は「要約対象の会話を読む別リクエスト」で、キャッシュが冷えていると全履歴を未キャッシュ入力として再処理するため、**大きなリクエスト**になる。とくに古いセッションの再開直後が最も高い。
- 記事の「離席前に /compact」は、離席が長いほどキャッシュが切れて逆効果になりうる（キャッシュ寿命はサブスクリプションで 1 時間、API キー利用では既定 5 分）。公式の推奨は「タスクの区切りで /compact」。

**⑥ 「high→medium effort で出力トークン約 45% 減」は出典不明**

- 「公開されたテスト系列」とのみ書かれ、特定できなかった（取れなかった）。公式 costs ページは effort を下げると節約になる点までは認めるが、数値は示さない。
- 切替のタイミングは記事の注意（最初に決める）が正しい。ただしモデルの組み合わせによっては effort 変更でキャッシュが保たれる（2.1 参照）。一方 `/model` の切替は常に全キャッシュ再計算。

**⑦ codesight の数値は推定式ベース、かつ鮮度に注意**

- 「9x〜13x」は README の推定式による見積もりで、実際に Claude Code が節約した量の測定ではない。コストとして、生成した文脈パック自体（README の例で 約 3.6k〜5k トークン）を毎セッションの入力に載せる分は差し引きが必要。
- npm の最終公開は 2026-07-27（1.19.0）、GitHub star は 1,417（2026-10-17 時点）で、他の紹介ツールに比べ小規模。コードは未確認。`--hook` は git の pre-commit フックを仕込む動作（README 記載）なので、導入前に内容の確認が要る。

**⑧ 記事全体に欠けている観点: 来歴・セキュリティ・個別のコスト**

- 外部導入物（スキル、プラグイン、フック、`curl | sh`、ローカルプロキシ）を6件勧めるが、リスクへの言及がない。詳細は 2.3。
- 記事自身が「名前の紛らわしさ」にも触れていない。npm の `rtk` は無関係の別パッケージ（cliffano のリリース管理ツール、4.3.0）。記事は npm 経由を勧めていないが、`npm i rtk` と取り違える危険はある（`rtk gain` の確認を勧める点だけは適切）。
- Headroom は匿名ビーコンが**既定で有効**（`HEADROOM_TELEMETRY=off` 等で無効化）。superpowers も brainstorming の可視化機能でバージョン情報を送る任意のテレメトリがある（`SUPERPOWERS_DISABLE_TELEMETRY`）。
- rtk の配布物は 3 種類あり、Apache-2.0 版（OSS）とエンジン同梱版（BUSL-1.1 を含む）がある。商用提供でなければ無償だが、同名バイナリで併存できない。社内ルールで確認が要る。

### 2.3 コスト側（追加費用・手間・失敗モード）とセキュリティ

| 項目 | 追加で発生するもの | 失敗モード／リスク |
| --- | --- | --- |
| codesight | 文脈パック（数千トークン）を毎セッションに載せる。再生成の手間 | 古い文脈パックが誤誘導する。`--hook` はコミット時に動く |
| superpowers | SessionStart フックの案内文を毎回注入、サブエージェント増による総量増 | 短い作業に過剰な手順が走る。テレメトリ（任意） |
| cost-mode | 説明文が常時一覧に載る。有効時は出力を削る指示 | 簡潔化で必要な説明が欠ける。効果は未計測（README 自認）。説明文に「budget, cost, tokens に言及すると自動発動」とあり、意図せず有効になる |
| rtk | フックが `settings.json` に追記される。出力が要約されるため元の出力を見ない | 要約で重要行が落ちる。`curl \| sh` で実行ファイルを取得する。ライセンス版の選択 |
| Headroom | ローカルプロキシ（Python 依存が重い）の常駐、通信経路の変更 | API 呼び出しがプロキシ経由になる（鍵・通信の信頼境界が増える）。圧縮が可逆でも、取り出し（`headroom_retrieve`）のぶんの往復が増える。ビーコンが既定で有効 |
| 段階的スキル | スキルの設計・保守の手間 | スキルが発動しない（説明文が弱い）と指示が効かない |
| /compact ほか | /compact は大きな要約リクエスト | 要約で細部が落ちる（コンテキストの喪失） |
| サブエージェント | 各エージェントが自分のリクエストを上乗せ | 総トークンは増えうる。主会話の肥大だけが減る |
| コードインテリジェンス | 言語サーバの別途導入 | クラウドセッションでは動かない（公式記載） |
| モデル／effort 切替 | 切替直後に全キャッシュ再計算の1ターン | 品質低下（Haiku は難度の高い課題で正答率が下がる） |

セキュリティの観点（記事に記載なし）:

- `SKILL.md` やフックは Claude への命令そのものになる。導入前に全文を読むこと。特に rtk（`settings.json` へのフック書き込み）、superpowers（SessionStart フック）、codesight（`--hook`）は**任意コマンドが自動実行される経路**を作る。
- 「`curl -fsSL ... | sh`」「`pip install "...[all]"`」は、取得したコードをそのまま実行する。バージョン固定・ハッシュ確認・隔離環境での試用が望ましい。
- 業務データを扱う環境では、Headroom のようにプロンプトを通過させるプロキシを入れる前に、通信経路・ログ・テレメトリの扱いを社内のセキュリティ担当と確認する。
- 本検証ではどのリポジトリのコードも実行していない。上記は README・設定ファイルの記述に基づくもので、**実装の安全性そのものは未検証**。

### 2.4 リポジトリの規模（2026-10-17 時点、GitHub API / レジストリ）

| 対象 | star | 最終 push | 備考 |
| --- | --- | --- | --- |
| obra/superpowers | 300,891 | 2026-10-10 | MIT |
| rtk-ai/rtk | 83,669 | 2026-10-17 | Apache-2.0 ＋ BUSL-1.1（エンジン） |
| headroomlabs-ai/headroom | 75,550 | 2026-10-17 | Apache-2.0。PyPI `headroom-ai` 0.41.0 |
| Sagargupta16/claude-cost-optimizer | 38 | 2026-10-14 | MIT。cost-mode は未ベンチと自認 |
| Houseofmvps/codesight | 1,417 | 2026-07-27 | MIT。npm 1.19.0 |
| obra/superpowers-marketplace | 1,301 | 2026-10-10 | MIT |

cost-mode の元リポジトリは star 38 と小規模で、記事の「30〜60%」を支える実績は見当たらない。

---

## 3. 総合評価

- **ツールの実在とコマンド: ほぼ正しい。** 6件すべてのリポジトリ／パッケージが実在し、記事のインストール手順は各 README と一致した（npx・pip・curl は実行せず、レジストリ側と README の確認のみ）。
- **組み込み機能（項目6〜10）の記述: 概ね正確。** /clear、/context、/compact、サブエージェント、コードインテリジェンス、モデル切替は公式の costs / prompt-caching ページと整合する。実際に費用への影響が大きいのはこの組み込み側。
- **数値の主張: 弱い。** 「$13」は Anthropic の平均値の借用で、積み上げの実測がない。各ツールの削減率は宣伝文句・自社ベンチ・推定式で、しかも「自分の対象部分」にしか効かない。superpowers の 9〜14% と effort の 45% は出典が取れなかった。
- **欠落: 追加コスト、セキュリティ、来歴。** 記事はコスト削減側だけを述べ、固定費（フック注入・文脈パック）、サブエージェントによる増加、テレメトリ、フック自動実行のリスクに触れていない。

### 採用するなら

1. まず**組み込み機能と運用**から。`/usage` で自分の消費を測り、/clear をタスク区切りで、CLAUDE.md を 200 行未満にして手順をスキル化、定型作業はモデル・effort を下げる。追加導入なしで公式に裏が取れている。
2. 次に**コードインテリジェンス・プラグイン**（公式マーケットプレース、型付き言語のみ、言語サーバ別途導入）。
3. **rtk** は効果が大きい可能性があるが、導入前に `rtk init -g --dry-run` 相当の確認と `settings.json` の差分確認を行い、`rtk gain` と `/usage` で前後比較する。要約で重要行が落ちる失敗に注意。
4. **Headroom** は通信経路が変わるため、機密を扱わない検証環境で `headroom savings` を取ってから判断する。
5. **codesight・cost-mode・superpowers** は節約目的では優先度を下げる。superpowers は品質・手戻り削減のワークフローとして評価し、トークン節約の根拠にはしない。cost-mode は効果未測定（提供元自認）。
6. どの導入物も、導入前に SKILL.md・フック・インストーラを全文読み、前後の `/usage` で自分のワークロードを A/B 測定すること。**「$13/日」を達成目標にする場合は、まず自分の現状の1日平均を測ること。**

### 取れなかったもの

- 記事の「200k〜400k トークン／日」「300k 級」の出典
- superpowers の「9〜14% 減」の統制比較
- cost-mode の「30〜60%」の測定根拠（README がベンチ未実施と自認）
- 「high→medium effort で出力 45% 減」の出典
- `/brainstorm` `/write-plan` `/execute-plan` が現行版で使えるか
- 記事が言及する Anthropic の「maximizing value」記事そのもの（公式 costs ページの内容とは整合するが、記事の原典は特定できず）
- 各ツールの実コードの安全性（取得・実行していない）

---

## 参考リンク

- 記事本体: Medium / Nitin Gavhane（URL は原本PDF側を参照）
- [Manage costs effectively（Claude Code 公式）](https://code.claude.com/docs/en/costs)
- [Prompt caching（Claude Code 公式）](https://code.claude.com/docs/en/prompt-caching)
- [Commands（Claude Code 公式）](https://code.claude.com/docs/en/commands)
- [Subagents（Claude Code 公式）](https://code.claude.com/docs/en/sub-agents)
- [Skills（Claude Code 公式）](https://code.claude.com/docs/en/skills)
- [Model configuration（Claude Code 公式）](https://code.claude.com/docs/en/model-config)
- [Code intelligence plugins（Claude Code 公式）](https://code.claude.com/docs/en/plugins/code-intelligence)
- [Houseofmvps/codesight](https://github.com/Houseofmvps/codesight) / [npm: codesight](https://www.npmjs.com/package/codesight)
- [obra/superpowers](https://github.com/obra/superpowers) / [obra/superpowers-marketplace](https://github.com/obra/superpowers-marketplace)
- [Sagargupta16/claude-cost-optimizer](https://github.com/Sagargupta16/claude-cost-optimizer)
- [rtk-ai/rtk](https://github.com/rtk-ai/rtk)
- [headroomlabs-ai/headroom](https://github.com/headroomlabs-ai/headroom) / [PyPI: headroom-ai](https://pypi.org/project/headroom-ai/)
