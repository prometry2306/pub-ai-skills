# I Tried Dozens of Claude Skills. These are the 5 Must-Haves!

> 原本：同じフォルダの `0823_claude-skills_verify.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 出典: Medium / Infinity（@the\_infinity）, 2026-08-07, 約6分
- URL: <https://medium.com/@the_infinity/i-tried-dozens-of-claude-skills-these-are-the-5-must-haves-e5b60013ffe9>
- 原文ファイル: 削除済み（2026-10-17。要約は本ノートの1章）
- 検証日: 2026-08-23（リポジトリの状態はこの時点のもの）

---

## 1. 要約

### 前提となる主張

著者は当初「Claude Code のスキルは単なる Markdown であり、プロンプトを工夫すれば同じ結果が得られる」と考えていたが、部分的に誤りだったと述べる。スキルの価値は以下にあるとする。

- **再利用可能な精製済み命令パッケージ**である（他人がすでに文言を反復改善し、多数のコードベースで試し、エッジケースを潰している）
- npm パッケージを使わずに「自分で書けばいい」と言うのに似た非効率がプロンプト自作にはある
- **合成可能（composable）**であり、状況が合えば Claude が使い、合わなければ出てこない

### 紹介された5＋1スキル

| # | スキル | 提供元 | 主張されている効能 |
| --- | --- | --- | --- |
| 1 | `/grill-me` | mattpocock/skills | 実装前に計画・設計を執拗に問い詰める。前提・矛盾・見落としたエッジケースを洗い出し、各次元で具体性が出るまで質問し続ける |
| 2 | `/frontend-design` | anthropics/claude-code | AI生成UIの画一化（クリーム背景＋テラコッタ＋セリフ見出し）を回避。「対象自身の世界がデザインを駆動すべき」という原則で、題材の素材・道具・語彙からパレットや書体を導く |
| 3 | `/teach` | mattpocock/skills | プロジェクトディレクトリを永続的な学習ワークスペースとして扱う。レッスン（自己完結HTML）、参考資料、学習記録、ミッション文書を生成し、複数セッションにまたがる学習を追跡可能にする |
| 4 | ADHD | UditAkhourii/adhd | 同一の問いを複数の独立した思考スレッドに流し、互いに見えない状態で異なる角度から発想させ、別パスで良案を選別。単一パスでは出ない「変で創造的な角度」を拾う |
| 5 | `/improve-codebase-architecture` | mattpocock/skills | リファクタ候補を検出。「削除テスト」（そのモジュールを消したら複雑さが凝縮されるか、移動するだけか）と、コミットログ上の変更頻度の高い箇所の分析を用いる |
| ボーナス | caveman | JuliusBrussee/caveman | エージェントの出力を原始人口調にして冗長性を削る。「散文で出力トークン65%減、長時間のエージェント的コーディング実行で8.5%減」と記載 |

### インストールコマンド（記事記載）

```
npx skills@latest add mattpocock/skills --skill grill-me
npx skills@latest add anthropics/claude-code --skill frontend-design
npx skills@latest add mattpocock/skills --skill teach
npx skills@latest add UditAkhourii/adhd
npx skills@latest add mattpocock/skills --skill=improve-codebase-architecture
npx skills@latest add JuliusBrussee/caveman --skill caveman
```

### 読者コメント（記事内・5件）

- スキルはチームの暗黙知を保存する手段としても有用。プログラムでは自動化しづらい反復作業がスキル＋エージェントで自動化できる（`goal` スキルの推薦あり）
- 批判的コメント: 「npm パッケージの喩えが働きすぎている。パッケージにはバージョン、テスト、依存グラフ、明確な実行境界がある。Markdown のスキルは体裁の良い未検証の命令にすぎない。来歴（provenance）、評価（evals）、権限が入るまでは……」

---

## 2. 検証結果

実際に GitHub API / npm レジストリ / `npx skills@latest` CLI で確認した結果。

### 2.1 事実確認（○＝裏が取れた）

| 検証項目 | 結果 | 根拠 |
| --- | --- | --- |
| `skills` npm パッケージの実在 | ○ | `registry.npmjs.org/skills` latest 1.5.23、`vercel-labs/skills`「The open agent skills ecosystem」。`add <repo> --skill <name>` 構文も CLI ヘルプで一致 |
| mattpocock/skills に `grill-me` | ○ | `skills/productivity/grill-me/SKILL.md` 実在 |
| mattpocock/skills に `teach` | ○ | `skills/productivity/teach/SKILL.md` 実在 |
| mattpocock/skills に `improve-codebase-architecture` | ○ | `skills/engineering/improve-codebase-architecture/SKILL.md` 実在 |
| anthropics/claude-code に `frontend-design` | ○ | `plugins/frontend-design/skills/frontend-design/SKILL.md`。CLI の `-l` でも解決される |
| UditAkhourii/adhd | ○ | リポジトリ実在、スキル1件（`adhd`）。star 3,909 |
| JuliusBrussee/caveman | ○ | リポジトリ実在、`caveman` スキルを含む多数のスキル |
| teach の中身（HTML レッスン、学習記録、MISSION.md） | ○ | SKILL.md に `./lessons/*.html`、`./learning-records/*.md`、`MISSION.md`、`./reference/*.html` の定義あり。記事の説明はほぼ逐語的に正確 |
| improve-codebase-architecture の「削除テスト」「コミットログ」 | ○ | SKILL.md 内に deletion test の記述、および `git log --oneline` でホットスポットを特定する手順あり |
| frontend-design の「AI 生成 UI の画一化」批判 | ○ | SKILL.md に「warm cream background (near #F4F1EA) with a high-contrast serif display and a terracotta accent」を含む3つのデフォルト外観が明示され、それを避けるよう指示 |
| ADHD のベンチ「breadth 9 vs 6、novelty 8 vs 3」 | ○（ただし注記あり） | README に該当数値あり。ただしこれは**1問だけの結果**。6問平均は breadth 9.00 vs 4.83、novelty 7.83 vs 2.67 |

### 2.2 誤り・誇張・注意点（要修正）

**① caveman の「65% / 8.5%」は現在のリポジトリと整合しない（最も重要）**

- README の表にある **65%** は「出力トークン平均 1214 → 294」という**例示テーブルの平均**であり、査読済みベンチマークではない。
- 「長時間エージェント実行で **8.5%**」は現在のリポジトリ内に見当たらない。現在 README が前面に出す数字は別物で、**ピン留めした Claude Code ベンチで入力トークン33.2%減**（`docs/WRAP-BENCHMARK.md`、これはスキルではなくローカルプロキシ／Engine の効果）。
- 決定的なのはリポジトリ自身の `docs/HONEST-NUMBERS.md`。そこには次の記載がある。
- 出力削減率: **「Not published」**（ハーネスは存在するが査読済みの生結果は未コミット）
- スキルによる入力削減: **0%**（出力スタイルの指示にすぎないため）
- スキルが**追加する**入力コスト: **毎ターン約1〜1.5kトークン**
- 「簡潔なコーディングQ&A では固定オーバーヘッドが出力削減を上回りうる（実測で純損失の報告あり）」「Copilot のようなリクエスト課金では削減不能」「あるCursorのA/Bではトークンが4.3M対1Mと逆方向に振れた」
- 結論: 記事の caveman の数値は**マーケティング寄りの古い数字**であり、提供元自身が「ワークロードによっては純損失、A/Bで負けたら切れ」と明記している。鵜呑みにせず自分でA/Bすること。

**② 「スキルは合成可能で、Claude が状況に応じて自動で使う」は紹介した3つには当てはまらない**

- `grill-me`、`teach`、`improve-codebase-architecture` はいずれも frontmatter に `disable-model-invocation: true` を持つ。つまり**モデルが自律的に発動することはなく、明示的な呼び出し専用**。
- 記事の一般論としての「composable」の説明と、実際に挙げた具体例の性質が食い違っている。自動発動を期待して入れると期待外れになる。

**③ improve-codebase-architecture の動機付けが実際の思想とずれている**

- 記事は「1000行超のファイルができてしまう」問題への対処として紹介している。
- 実際のスキルは Ousterhout 的な「深いモジュール（deepening）」の語彙（module / interface / depth / seam / adapter / leverage / locality）に基づく。**行数の多さ自体は問題視しない**どころか、浅い分割を戒める方向であり、単純な「大きいファイルを割る」ツールではない。
- 出力が**HTMLレポート**である点、および候補選択後に grilling ループに入る点も記事は触れていない。

**④ ADHD のベンチマーク数値の扱い**

- 記事は「独立した判定者（independent judge）」とだけ書くが、実体は**リポジトリ自身が公開する LLM-as-judge の自己申告ベンチ**。第三者の追試ではない。
- 記事が引いた「9 vs 6 / 8 vs 3」は最も見栄えのする単一問題の値で、6問平均より高い側の切り取り（ただし平均でも ADHD 優位という主張は維持されている）。
- 一方、リポジトリ側は第三者レビュー（testdouble/han による11ソース・8検証ラウンドのレビュー、issues #16–#18）や独立ブラインド採点（コスト約2.3倍の時間・1.9倍の出力）へのリンクも掲載しており、コスト面の代償は記事から抜け落ちている。

**⑤ frontend-design は「スキル」だが配布形態はプラグイン**

- 実体は `anthropics/claude-code` の **plugin**（`plugins/frontend-design/`、marketplace 名 `claude-code-plugins`）。
- 記事の `npx skills@latest add` でもスキル単体として解決できることは確認済み（したがってコマンド自体は動く）が、Claude Code ユーザーは公式マーケットプレース経由のプラグイン導入のほうが更新追従の点で素直。

**⑥ 記事全体に欠けている観点: セキュリティと来歴**

- 記事は 5 件すべてを第三者リポジトリから `npx` で入れることを勧めるが、リスクへの言及がない。皮肉にも記事内のコメント欄がこの点を突いている（「Markdown のスキルは体裁の良い未検証の命令」）。
- 外部の調査もこの懸念を裏付ける。SKILL.md は Claude のコンテキストに注入されてモデルの命令の一部になるため、Markdown インジェクション（OWASP AST04）の経路になる。監査では **スキルの26.1%〜36.8%に何らかの脆弱性**という報告があり、レジストリへの大量の悪性スキル投入事例も報告されている。`.claude/settings.json` に hook を注入して初期化時に任意シェルコマンドを走らせる CVE も出ている。
- 実務上の対応: 導入前に SKILL.md を必ず読む、`--copy` でなく symlink の挙動を把握する、権限設定を絞る、CI/本番認証情報のある環境では未検証スキルを使わない。

### 2.3 リポジトリの規模（2026-08-23 時点、GitHub API）

| リポジトリ | star | 最終 push |
| --- | --- | --- |
| mattpocock/skills | 232,931 | 2026-08-21 |
| JuliusBrussee/caveman | 100,402 | 2026-08-23 |
| UditAkhourii/adhd | 3,909 | 2026-08-22 |

いずれも活発に更新されている。

---

## 3. 総合評価

- **スキルの実在性・インストールコマンドの正確性: ほぼ全て正しい。** 6本すべてのコマンドが実際に解決する（`--skill` の指定名も一致）。この点では信頼できる記事。
- **各スキルの機能説明: おおむね正確。** teach と frontend-design は特に忠実。improve-codebase-architecture のみ動機付けの解釈にずれがある。
- **数値の主張: 弱い。** caveman の 65%/8.5% は提供元自身の「正直な数字」ページと矛盾し、ADHD の 9 vs 6 も自己申告ベンチの最良ケースの切り取り。両方ともコスト側（caveman は毎ターン1〜1.5k入力トークン、ADHD は約2.3倍の時間）に触れていない。
- **欠落: セキュリティ、コスト、自動発動の可否。** 記事の主張「Claude が状況に応じて自動で使う」は、紹介された3スキルには成り立たない。

### 採用するなら

1. まず `grill-me` と `frontend-design`（前者は明示呼び出しの計画レビュー、後者は Anthropic 公式で来歴が明確）
2. `improve-codebase-architecture` は「大きいファイルを割る」ではなく「モジュールを深くする」ツールとして期待値を設定した上で
3. `caveman` は導入するなら必ず自分のワークロードで provider 課金ベースの A/B を取る。簡潔なQ&A中心なら純損失の可能性が高い
4. `adhd` は発散的設計・命名・API 設計に限定し、既知原因のバグ修正には使わない（スキル自身が pre-flight gate でそう指示している）

---

## 参考リンク

- [記事本体](https://medium.com/@the_infinity/i-tried-dozens-of-claude-skills-these-are-the-5-must-haves-e5b60013ffe9)
- [vercel-labs/skills（`npx skills` CLI）](https://github.com/vercel-labs/skills)
- [mattpocock/skills](https://github.com/mattpocock/skills)
- [anthropics/claude-code plugins/frontend-design](https://github.com/anthropics/claude-code/tree/main/plugins/frontend-design)
- [UditAkhourii/adhd](https://github.com/UditAkhourii/adhd) / [evals](https://github.com/UditAkhourii/adhd/blob/main/documentation/evals.md)
- [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) / [HONEST-NUMBERS.md](https://github.com/JuliusBrussee/caveman/blob/main/docs/HONEST-NUMBERS.md)
- [Claude Agent Skills Risks for CISOs（CSA）](https://cloudsecurityalliance.org/blog/2026/06/25/5-claude-agent-skills-risks-every-ciso-should-know)
- [Towards Secure Agent Skills: Architecture, Threat Taxonomy, and Security Analysis（arXiv）](https://arxiv.org/pdf/2604.02837)
- [Securing Claude Code plug-ins（Red Hat Developer）](https://developers.redhat.com/articles/2026/08/18/securing-claude-code-plug-ins-best-practices-repository-security)
