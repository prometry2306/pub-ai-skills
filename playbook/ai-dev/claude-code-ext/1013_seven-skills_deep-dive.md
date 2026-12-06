# 「100以上試して残った7つの Claude Skills」の深掘り — 一次情報（リポジトリ・SKILL.md）で確かめる

> 原本：同じフォルダの `1013_seven-skills_deep-dive.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 位置づけ: 調査ノート。要約記事に出てくる7つのスキルを、公開リポジトリの README と SKILL.md で確かめた
- 元の記事: Medium「I tested 100+ Claude Skills. Only 7 survived.」（AI Engineering Simplified、Divy Yadav 氏）<https://medium.com/ai-engineering-simplified/i-tested-100-claude-skills-only-7-survived-304012a2cb2d>
- 関連: <0823_claude-skills_verify.md>（外部スキルの調査と検証）、AGENTS.md（外部スキルの取り扱い）
- 検証日: 2026-10-13（リポジトリの状態はこの時点のもの。star 数・更新日は日付とセットでのみ意味がある）

> **読んだ範囲の注意**: GitHub の API と raw ファイルを取得して読んだ。**SKILL.md の全文を読めたのは webapp-testing のみ**。skill-creator（本文33KB）、mcp-builder、Superpowers（4スキルの冒頭）、Caveman、UI/UX Pro Max、Brag は、冒頭・見出し・主要な節を読んだ範囲である。**導入前に、全文とスクリプトを読むこと**（`AGENTS.md` の方針）。インストールはしていない。

## 1. 7つの一覧（一次情報での確認）

| # | スキル | 出どころ | ライセンス | star 数 / 最終更新（2026-10-13 時点） | 形態 |
| --- | --- | --- | --- | --- | --- |
| 1 | Brag | latent-spaces/brag（2026-06 作成） | MIT | 15,544 / 2026-10-09 | スキル（+ /brag-slim）。プラグインでも配布 |
| 2 | Caveman | JuliusBrussee/caveman | Apache-2.0（LICENSE-MIT、TRADEMARKS もあり） | 111,269 / 2026-10-13 | スキル、プラグイン、**CLI、ローカルのプロキシ**、フック |
| 3 | Superpowers | obra/superpowers | MIT | 298,278 / 2026-10-10 | プラグイン（スキル15個 + 初期指示）。Anthropic の公式マーケットプレイスにも掲載（README の記載） |
| 4 | UI/UX Pro Max | nextlevelbuilder/ui-ux-pro-max-skill | MIT | 135,229 / 2026-10-12 | スキル + Python の検索スクリプト + データ（CSV）。npm の CLI（`uipro`）もある |
| 5 | Webapp testing | anthropics/skills の `webapp-testing` | Apache-2.0（スキル内の LICENSE.txt） | anthropics/skills 全体で 180,767 / 2026-10-09 | スキル + `with_server.py` + 例 |
| 6 | Skill creator | anthropics/skills の `skill-creator` | Apache-2.0（同上） | 同上 | スキル + エージェント定義3つ + スクリプト8つ + 評価ビューア |
| 7 | MCP builder | anthropics/skills の `mcp-builder` | Apache-2.0（同上） | 同上 | スキル + 参照文書 + 評価用スクリプト |

- 5〜7は、公式リポジトリ（anthropics/skills）の標準のスキル。リポジトリ全体のライセンスは API では「なし」と返る一方、**この3つのスキルのフォルダには Apache-2.0 の LICENSE.txt がある**。他のスキル（docx など）の条件は、確認していない。
- 元の記事の「7つ」は、1〜4が第三者の製品、5〜7が Anthropic の公式の例、という構成。

## 2. 各スキルの深掘り

### 2.1 Brag — 作ったものの起動動画を作る

| 項目 | 内容（README・SKILL.md） |
| --- | --- |
| 何をするか | プロジェクトのコードを読み、短い（約15〜25秒）起動動画を作る。BGM、動き、投稿用の文面付き。**1コマンド**（`/brag`） |
| 仕組み | `/brag` が物語（切り口、トーン、見せる場面）を決め、**Hyperframes**（HeyGen の動画生成のツール）に、絞った指示（brief）を渡す。Hyperframes が組み立て・時間調整・書き出しを行う |
| 出力 | `brag-output/` に、`brag-plan.md`（絵コンテ）、構成の brief、投稿文、`brag.mp4` |
| 手順 | 1. プロジェクトの調査（9つの質問に答えられるまで） → 2. 計画と絵コンテ → 3. 脚本 → 4. Hyperframes へ → 5. 検証・書き出し・投稿文 |
| オプション | `--tone`（preset: default／polished／yc-parody／chaotic／deadpan／cinematic／app-store、または自由な指示）、`--format`（landscape／vertical／square）、`--duration`、`--no-music`、`--no-sfx`、`--voice`（ナレーション。既定はオフ） |
| 必要なもの | Node.js 22+、**FFmpeg**、Hyperframes の CLI（`npx hyperframes`） |
| 派生 | `/brag-slim`: Opus 5.5 向けの軽量版（Hyperframes なし、同梱素材なし、サイトの URL も受け取れる）。**Opus 5.5 では自動で slim に切り替わる**（`--full` で従来の流れ） |
| 周辺 | 実行を代行する Web サービス letsbrag.app がある（サイトのリンクを貼ると動画ができる） |

- **元の記事との整合**: 「1コマンドで、音楽・動き・投稿文付きの動画」は一致。**「HTML・CSS・JavaScript で動画を組み立てる」は、README・SKILL.md の冒頭からは確認できなかった**（Hyperframes の仕組みの説明は未取得）。
- 注意: ①プロジェクトのコードを読む、②**`npx` で外部のパッケージを実行する**、③FFmpeg を動かす、④Web サービス版は、サイトの URL を外部に渡す。**業務で使う場合は、使う前に取り扱いを決める。**

### 2.2 Caveman — 説明を縮める

| 項目 | 内容 |
| --- | --- |
| 何をするか | 応答を、**挨拶・前置き・まとめ・言い淀み**を省いた簡潔な口調にする。コード、コマンド、パス、エラー文、数値は、そのまま。否定語（not／never／no／only）は削らない |
| 規則 | 答えが先／1文1概念（ASD-STE100: 20語以内、能動態）／意味は落とさない／ペイロードは原文のまま／ツール実行中は黙る／**セキュリティ警告、取り消せない操作、手順の順序が重要な場合は、通常の文に戻す** |
| 強度 | `/caveman`、`/ultracave`（さらに短く）、`/megacave`（漢文調）。`stop caveman` で解除 |
| リポジトリの実体 | スキルだけでなく、**npm の CLI、ローカルで動くプロキシ（あなたの鍵・ログインを使う）、フック、MCP、拡張**まで含む大きなプロジェクト。skills/ には、commit・review・compress・explore・setup など29項目 |

- **元の記事との整合**: 「出力側だけが縮む」「ターンごとに少しの負担」「簡潔なタスクでは、かえって高くつくことがある」は、**独立した検証と整合する**。
- JetBrains の A/B 試験（Denis Shiryaev 氏のブログ、2026-07）: SkillsBench の約86タスク、Claude Code、3回実行。**出力トークンの削減は約8.5%**（592k → 542k）。品質は有意な差なし（符号検定 p=0.82、平均スコア 0.326 対 0.311）。**総コストは11.6%高かった**（1件の外れ値による）。「65%」は**チャット形式の質疑応答に当てはまる数字**で、コーディングエージェントには当てはまらない、と述べている。強制的に有効化した条件は、最良のケースの上限。
- README の他の数値: Adobe Research の論文（8つのモデルで、コストが1.4〜2.4倍低下）、プロキシで入力トークンが33.2%減（54回の実行）。**これらは未検証**（README の記載）。
- **記事の「約5分の1の語数」**は、README の例（63トークン → 20トークン）と同じ種類の数字。**コーディング作業全体の削減とは別**。
- 注意:
- **プロキシは、API の通信の間に入る**ため、信頼の範囲が大きい。スキルだけ使うなら、README が別に「スキルだけ入手」の方法を示している。
- **本リポジトリの運用と衝突しうる。** `AGENTS.md` は、ユーザーへの応答を**日本語の丁寧語**に固定し、簡略体を指示するプラグイン・フックより優先する。Caveman を入れる場合は、**文書の成果物や、丁寧語の会話には適用しない**運用が前提。

### 2.3 Superpowers — 開発の規律を自動で起動する

| 項目 | 内容 |
| --- | --- |
| 何をするか | 「コーディングエージェント向けの、完全な開発方法論」。ビルドを始めると、**いきなりコードを書かず**、まず何を作りたいかを聞き、仕様を短い塊で見せて承認を得る。承認後に、**新人でも実行できる粒度の実装計画**を作り、「go」で**サブエージェント駆動の開発**（各タスクを実行・レビュー）を進める |
| 構成（スキル15個） | brainstorming、writing-plans、executing-plans、subagent-driven-development、dispatching-parallel-agents、test-driven-development、systematic-debugging、verification-before-completion、requesting／receiving-code-review、using-git-worktrees、finishing-a-development-branch、writing-skills、using-superpowers、diagnosing-superpowers |
| 起動 | スキルは**自動で起動**する（`using-superpowers` の説明が、会話の最初に読み込ませる）。何も特別な操作は要らない |
| 導入 | Claude Code: `/plugin install superpowers@claude-plugins-official`（公式のマーケットプレイス）。他の多くのエージェント（Codex、Cursor、Gemini CLI など）にも対応 |

読んだ4つのスキルの要点（SKILL.md の冒頭）:

| スキル | 中心の規則 |
| --- | --- |
| brainstorming | 創作的な作業の前に必須。**最初の1通は、「質問を飛ばして始めてもよい」という一言と、状況を描かせる開いた質問1つだけ**。要求が明確（例:「アイコンをコーンフラワーブルーに」）なら、すぐ実行する |
| test-driven-development | **「失敗するテストなしに、本番コードを書かない」**。テストより先にコードを書いたら、**消してやり直す**（参考として残すのも不可）。「今回だけ飛ばす」は、合理化として戒める。例外（使い捨て、生成コード、設定）は、人に確認 |
| systematic-debugging | **「根本原因の調査なしに、修正しない」**。急いでいるとき、「簡単な修正」に見えるとき、何度か試して直らないときほど、飛ばさない |
| verification-before-completion | **「新しい検証の証拠なしに、完了と言わない」**。主張の前に、証明するコマンドを特定 → 全体を実行 → 出力を読み → 確認 → その後に主張する |

- **元の記事との整合**: 4つの規律（要件が分かるまで書かない、小さく検証できる計画、テスト先行、診断なしに直さない）は、一致。
- 注意:
- 規則が**非常に厳格**（「例外なし」「消してやり直す」）。小さな作業や、プロトタイプでは、負担になりうる。
- **常に起動するため、コンテキストの消費と、会話の入り方への影響が大きい。** 常用する前に、小さなプロジェクトで挙動を確かめる。
- README に「Visual companion telemetry」の節と、企業向けの商用サービスの案内がある。**テレメトリの内容は、本ノートでは読めていない。導入前に確認する。**

### 2.4 UI/UX Pro Max — デザインの参照集を、検索できる形で渡す

| 項目 | 内容（SKILL.md） |
| --- | --- |
| 規模 | 79の様式（50が有効）、192の製品別の配色と推論プロファイル、74のフォントの組み合わせ、119の UX ガイドライン、105のアイコン、17の GSAP プリセット、25のチャート |
| 仕組み | **Python の検索スクリプト**（`search.py`、外部依存なし）が、ローカルの CSV（styles、colors、typography、ux-guidelines、products、ui-reasoning など）を引く。「新規ページ・全体の方向性」は `--design-system`、「個別の課題」は `--domain` を指定する |
| 優先順位（10段階） | 1 アクセシビリティ（重大）／2 タッチと操作（重大）／3 性能／4 様式の選択／5 レイアウトとレスポンシブ／6 文字と色／7 アニメーション／8 フォームとフィードバック／9 ナビゲーション／10 チャートとデータ |
| 例 | コントラスト 4.5:1、タップの最小 44×44px、CLS < 0.1、モバイルファースト。避ける: フォーカスの枠の削除、ホバーだけへの依存、絵文字をアイコンに使う、すべての遷移に同じ時間 |
| 使わない場面 | バックエンドの処理、API／DB の設計、見た目に関係しない性能、インフラ |
| v2.0 の目玉 | **デザインシステムの生成**（プロジェクトの要件から、パターン、配色、フォントなどを推論して出す） |

- **元の記事との整合**: 「名前の付いた様式、業種別の配色、フォントの組み合わせを、検索できる参照集として」は一致。「fintech とヘルスケアで、それぞれの配色が出る」は、`products.csv`／`ui-reasoning.csv` の仕組みと整合（実際の出力は、試していない）。
- 注意: データの量が大きい（`google-fonts.csv` は約750KB、`styles.csv` は約150KB）。**フォントやアイコン（Phosphor）のライセンスは、成果物に使う前に確認する**（リポジトリに `google-font-licenses.json`、`data-provenance.json` がある）。README に、寄付の案内や他の自社プロジェクトの宣伝が多い。

### 2.5 Webapp testing — Playwright で、実ブラウザを操作して確かめる

SKILL.md は約3.9KB（全文を読めた）。

| 項目 | 内容 |
| --- | --- |
| 方針 | **Python の Playwright スクリプトを書いて**、ローカルの Web アプリを検証する。ヘッドレスの chromium |
| 補助 | `scripts/with_server.py`: **サーバーの起動と終了を管理**（複数可。例: バックエンド + フロントエンド）。**まず `--help` を実行し、必要でない限り、ソースを読まない**（ブラックボックスとして使う） |
| 判断の木 | 静的な HTML なら、直接読んでセレクタを特定。動的なアプリなら、サーバーが動いているかで分岐し、**偵察してから操作**（描画の完了を待つ → スクリーンショット／DOM の検査 → 描画後の状態からセレクタを特定 → 操作） |
| 落とし穴 | **動的アプリでは、`networkidle` を待ってから DOM を検査する**（待たずに検査するのは、誤り） |
| 例 | 要素の発見、静的 HTML の自動化（file://）、コンソールログの取得 |

- **元の記事との整合**: 「描画の完了を待ち、操作し、スクリーンショットを撮り、開発サーバーを起動・停止する」は一致。
- 注意: `with_server.py` は、**引数に渡したコマンドを実行する**（`--server "npm run dev"`）。自分が書いたコマンド以外を渡されないように、呼び出す側で確認する。対象は**ローカルのアプリ**。

### 2.6 Skill creator — スキルを、評価しながら育てる

SKILL.md は約33KB。

| 項目 | 内容 |
| --- | --- |
| 流れ | 意図の把握（何をさせるか、いつ起動するか、出力の形式、試験するか） → 聞き取りと調査 → SKILL.md の下書き → **試験用プロンプトを実行** → 質的・量的に評価 → 書き直し → 繰り返し → 試験の拡大 → **説明文（description）の最適化** |
| スキルの構造 | `SKILL.md`（必須）+ `scripts/`（決まった処理）+ `references/`（必要なときだけ読む資料）+ `assets/`（出力に使うファイル） |
| **段階的な開示（3層）** | (1) メタデータ（name + description）: **常にコンテキストにある（約100語）**／(2) SKILL.md の本文: 起動時に読み込む（**500行未満が理想**）／(3) 同梱の資料: 必要に応じて（スクリプトは、読み込まずに実行できる）。領域ごとに分けるなら、`references/aws.md` のように分け、**関係する1つだけを読ませる** |
| 評価の流れ | **スキルあり**と**ベースライン（スキルなし）を、同じターンで同時に実行** → 実行中に、判定の項目（アサーション）の下書き → 時間などの記録 → **採点・集計・ビューア**の起動 → フィードバックを読む → 改善 → 新しい反復のフォルダで再実行（前回と比較） |
| 改善の考え方 | フィードバックから**一般化**する（何百万回も使われる前提）／**プロンプトを軽くする**（役に立たない部分は外す。出力だけでなく**実行の記録（トランスクリプト）**を読む）／**理由を説明する**（モデルは賢い。機械的な命令より理由）／試験を通して**共通の作業（同じ補助スクリプトを各実行が書いている）を見つけ、スクリプトとして同梱する** |
| 発展 | **ブラインド比較**（2つの版の優劣を、盲検で比較。任意） |
| **説明文の最適化** | 説明文は、**起動するかを決める主な仕組み**。**20個の試験クエリ**（起動すべきもの／すべきでないもの）を作り、確認し、最適化のループを回して、結果を適用する。**「簡単すぎるクエリは、説明の良し悪しにかかわらず、スキルを起動しない」**（Claude は、自分では難しい作業にだけ、スキルを参照する） |
| 同梱物 | エージェント: `grader.md`、`comparator.md`、`analyzer.md`。スクリプト: `run_eval.py`、`run_loop.py`、`improve_description.py`、`aggregate_benchmark.py`、`generate_report.py`、`package_skill.py`、`quick_validate.py`。評価のビューア |

- **元の記事との整合**: 「下書き、試験用プロンプト、実行、確認」と「説明文を磨くスクリプト」は一致。**元の記事は、ベースライン比較と、段階的な開示には触れていない**（こちらが、本質に近い）。
- 注意: **スキルの作成を、実行して試す仕組み**のため、多くの実行（サブエージェント）を起動し、時間とトークンを使う。Claude.ai 向け、Cowork 向けの指示も含む。

### 2.7 MCP builder — MCP サーバーを、品質を確かめながら作る

SKILL.md は約9KB。

| 段階 | 内容 |
| --- | --- |
| 1. 調査と計画 | 現代的な MCP の設計を理解する: **API の網羅と、ワークフロー用ツールのバランス**／ツール名は、一貫した接頭辞（例: `github_create_issue`）と動詞で／**コンテキストの管理**（簡潔な説明、絞り込み、ページ分割）／**行動を導く、具体的なエラー文**。プロトコルの仕様と、SDK の資料を読む。推奨の構成は、**TypeScript、トランスポートは Streamable HTTP（ステートレスな JSON）、ローカルは stdio** |
| 2. 実装 | プロジェクトの構成、基盤、ツール。入力は **Zod／Pydantic** で制約と説明、出力は `outputSchema`／`structuredContent`、非同期、エラー処理、ページ分割。**アノテーション**: `readOnlyHint`、`destructiveHint`、`idempotentHint`、`openWorldHint` |
| 3. 確認と試験 | DRY、一貫したエラー処理、型の網羅。ビルドと、**MCP Inspector**（`npx @modelcontextprotocol/inspector`）での試験。Python は `py_compile` |
| 4. 評価 | **10個の評価用の質問**を作る。条件: 独立している／読み取りだけ／複雑（複数のツール呼び出し）／現実的／**文字列の比較で検証できる単一の答え**／時間で変わらない。形式は XML（`<qa_pair>`）。**自分で解いて答えを確かめる** |

- **元の記事との整合**: 「対象のツールを理解し、関数名を設計し、サーバーを作る」は一致。**元の記事は、評価の段階（4）に触れていない**。
- 本リポジトリへの示唆は、「3. 総合評価」で述べる。

## 3. 総合評価

### 3.1 元の記事の位置づけ

7つのうち、**Anthropic の公式の3つ（5〜7）は、仕組みがはっきりしており、再現性が高い**。第三者の4つは、規模の大きなプロジェクトで、**機能は確認できたが、効果の数値は、自己申告が中心**（独立した検証が確認できたのは、Caveman の JetBrains の試験のみ）。記事の「残った7つ」という選別は、**筆者の個人的な体験**による。

### 3.2 このリポジトリでの優先度（本ノートの判断）

| スキル | 優先度 | 理由・条件 |
| --- | --- | --- |
| Skill creator | **高** | `skill-packaging`（本リポジトリのスキル整備の手順）と、**目的が重なる**。取り込める観点: **説明文の最適化（20個の試験クエリ）**、**ベースライン比較**、**段階的な開示（3層）**。そのまま入れるのではなく、**観点を `skill-packaging` に反映**する案が現実的 |
| MCP builder | **高** | 本リポジトリの `knowledge` の MCP サーバーの作成と、考え方が同じ。**既に取り入れている点**: 読み取り専用のアノテーション（`readOnlyHint` など）、行動を導くエラー文、結果の絞り込み。**未実施**: ステップ4の**評価用の質問**（`knowledge/40_eval` の評価問題が近いが、MCP を経由した評価は未実施）。**違い**: 本リポジトリは Python + stdio（ローカル）で、公式の推奨（TypeScript + Streamable HTTP）とは異なる。**共有する場合に、再検討する** |
| Webapp testing | 中 | React などの画面の動作確認に使える。Playwright の導入が前提。`with_server.py` のコマンドの取り扱いに注意 |
| UI/UX Pro Max | 中〜低 | 画面を作る作業があれば有効。ライセンスと、データの規模を確認してから |
| Superpowers | 要検討 | 規律は有用だが、**常に起動し、厳格**。本リポジトリは、調査・文書の作業が中心で、コードを書く場面は少ない。**テレメトリの確認が先** |
| Caveman | **低（衝突あり）** | `AGENTS.md` の**丁寧語の方針と衝突**。効果も、JetBrains の試験では、コーディングで約8.5%。プロキシは信頼の範囲が大きい |
| Brag | 低 | 本リポジトリの用途と離れている。業務で使う場合は、外部へのコード・URL の取り扱いが論点 |

### 3.3 導入の手順（外部スキルの取り扱いに沿う）

1. `repos/` にクローンし（`clone_repos.sh` に追記）、**SKILL.md の全文とスクリプトを読む**（実行する処理、ネットワーク、フック）
2. ライセンスを確認する（Apache-2.0 の LICENSE.txt の表示義務など）
3. **認証情報のない環境で試す**
4. 効果は、**自分の作業で測る**（Caveman のように、宣伝の数字と実測が大きく違うことがある）
5. 入れたスキルの、**用途を説明できる状態を保つ**（元の記事の、「説明できないものから外す」という点検）

## 4. 確認できなかったもの

- 7つの SKILL.md の**全文**（webapp-testing 以外）と、同梱のスクリプトの中身
- Brag の「HTML・CSS・JavaScript で動画を組み立てる」という仕組み（Hyperframes の資料は未取得）
- Superpowers の**テレメトリ**の内容、フック（SessionStart など）の動作
- Caveman の**プロキシ**、フックの動作、README の Adobe Research の論文・Elastic の記事の数値（JetBrains の記事のみ確認）
- UI/UX Pro Max の、実際の出力（デザインシステムの生成）の質
- Skill creator の、実際の評価ループの挙動と、トークンの消費量
- Anthropic 公式のスキル（5〜7）以外の、anthropics/skills 内のスキルのライセンス

## 参考リンク

- anthropics/skills: <https://github.com/anthropics/skills（webapp-testing、skill-creator、mcp-builder>）
- obra/superpowers: <https://github.com/obra/superpowers>
- JuliusBrussee/caveman: <https://github.com/JuliusBrussee/caveman>
- JetBrains「Speak to AI agents like cavemen…」: <https://blog.jetbrains.com/ai/2026/07/speak-to-ai-agents-like-cavemen-tosave-tokens/>
- nextlevelbuilder/ui-ux-pro-max-skill: <https://github.com/nextlevelbuilder/ui-ux-pro-max-skill>
- latent-spaces/brag: <https://github.com/latent-spaces/brag>
