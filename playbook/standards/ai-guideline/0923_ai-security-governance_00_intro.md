# 0. 導入：なぜ今、AIのセキュリティ統制が必要か

> 原本：同じフォルダの `0923_ai-security-governance_00_intro.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 親ノート：[0923\_ai-security-governance\_outline.md](0923_ai-security-governance_outline.html)
- 調査日：2026-09-23（数値・規制の日付はこの時点のもの）
- 判定の凡例
- **確認済**：一次情報のページで数値・記述を確認した
- **二次**：報道・解説記事でのみ確認した（本文で使うときは「〜と報じられている」と書く）

## 要旨

AIのセキュリティ統制が「今」必要な理由は、次の4つの変化が同時に起きていることにある。

1. **利用の拡大**：生成AIが個人のツールから、業務システムと自律エージェントへ広がった
2. **リスクの顕在化**：AI固有のリスクが、統計とインシデントで現実の被害として表れている
3. **従来統制の限界**：境界防御や人のID管理だけでは、正規の権限で動くエージェントを止められない
4. **規制・ガイドラインの整備**：国内外で、統制の枠組みが具体的な期日つきで出揃ってきた

---

## 1. 利用の拡大：個人のツールから業務システム・エージェントへ

| 事実 | 出典 | 判定 |
| --- | --- | --- |
| 生成AIを「積極的に活用」または「領域を限定して活用」する方針を定めた日本企業は **68.9%**（2025年度調査）。前年度49.7%、前々年度42.7%から急増。大企業74.0%、中小企業58.1% | 総務省『令和8年版 情報通信白書』（2026年7月） | 確認済 |
| 経営層の81%が、12〜18か月以内にAIエージェントを中〜広範囲に組み込むと見込む（31か国・31,000人） | Microsoft『2025 Work Trend Index』（2025年4月） | 確認済 |
| 知識労働者の75%が職場で生成AIを利用し、利用者の78%は自前のAIを持ち込んでいる（BYOAI） | Microsoft & LinkedIn『2024 Work Trend Index』（2024年5月） | 二次 |
| 2026年までに企業アプリの最大40%がタスク特化型AIエージェントを組み込む（2025年は5%未満）と予測 | Gartner プレスリリース（2025-08-26） | 二次（予測値） |
| AI事業者ガイドラインの令和7年度更新は、背景として「AIエージェントやフィジカルAIの社会浸透によるリスク顕在化」を挙げている | 総務省・経産省「令和7年度更新内容」（2026-03-12） | 確認済 |

**論点**：利用の中心が「人がチャットで質問する」から「AIが権限を持って業務を実行する」へ移りつつある。統制の対象が、人の行動からシステムの挙動へ広がる。

## 2. リスクの顕在化：AI固有のリスクが統計に表れている

### 2.1 統計

| 事実 | 出典 | 判定 |
| --- | --- | --- |
| IPA「情報セキュリティ10大脅威 2026」組織編で、「AIの利用をめぐるサイバーリスク」が**初選出で3位**。内容は、理解不足による意図しない情報漏えい、出力を検証せずに信じ込むこと、AI悪用による攻撃の容易化・巧妙化 | IPA プレスリリース（2026-01-29） | 確認済 |
| 組織の13%がAIモデル・アプリへの侵害を経験し、そのうち97%はAIのアクセス制御が不適切だった。シャドーAIの多い組織は侵害コストが67万ドル高い。63%はAIガバナンス方針がないか策定中 | IBM『Cost of a Data Breach 2025』（2025-07-30） | 確認済 |
| 2026年版では世界平均の侵害コストが499万ドル。AIを使った攻撃は前年比56%増 | IBM『Cost of a Data Breach 2026』（2026-07-29） | 確認済 |
| 2026年版では、シャドーAIが関わる侵害が43%（前年20%）に増加 | 同上（報道経由） | 二次（分母の表記が記事で割れている） |
| 従業員の15%が会社の端末から生成AIを日常的に利用している | Verizon『2025 DBIR』Executive Summary | 確認済 |

### 2.2 リスクの類型（OWASP による整理）

OWASP Top 10 for LLM Applications 2025 から、本資料に関わる項目を挙げる。

| 項目 | 内容 | 本資料で扱う章 |
| --- | --- | --- |
| LLM01 プロンプトインジェクション | 入力や読み込んだ文書に仕込まれた指示でモデルが操られる | 4, 5 |
| LLM02 機密情報の漏えい | 入力・学習・出力を通じて情報が漏れる | 2, 3, 4 |
| LLM06 過剰な権限（Excessive Agency） | 機能・権限・自律性が過剰なエージェントが被害を広げる | 5 |
| LLM09 誤情報 | 誤った出力を検証せずに業務で使う | 2 |

LLM06 の対策として OWASP は、ユーザー本人の権限で最小権限のまま実行すること、影響の大きい操作は人が承認すること、認可は下流のシステムで強制すること（LLMの判断に任せない）を挙げている（確認済）。

### 2.3 代表的なインシデント

| 事例 | 概要 | 示す教訓 | 判定 |
| --- | --- | --- | --- |
| EchoLeak（CVE-2025-32711、Microsoft 365 Copilot、2025年6月） | 細工したメールを受け取るだけで、クリックなしに Copilot の参照範囲のデータが持ち出されうる脆弱性。修正済み、悪用の証拠はなし | 攻撃は「読まれるデータ」として入ってくる | CVE登録は確認済、手口の詳細は二次 |
| GitHub MCP「Toxic Agent Flow」（Invariant Labs、2025年5月） | 公開リポジトリの悪意ある Issue を読んだエージェントが、非公開リポジトリの情報を公開 PR に書き出した。コードの欠陥ではなく設計上の問題 | 正規の権限を持つエージェントが情報を持ち出す | 確認済 |
| Samsung の ChatGPT 経由の情報漏えい（2023年5月） | エンジニアが社内ソースコードを ChatGPT に入力し、同社は生成AIの利用を禁止した | 入力データからの漏えい。禁止だけでは解決しない（第3章） | 二次 |
| Moffatt v. Air Canada（2024年2月） | チャットボットの誤案内について、航空会社が責任を負うと判断された。「チャットボットは別主体」との主張は退けられた | AIの出力の責任は組織が負う | 二次 |
| Mata v. Avianca（2023年6月） | 弁護士が ChatGPT の生成した実在しない判例を引用し、制裁を受けた | 出力を検証せずに使うリスク | 二次 |

## 3. 従来統制の限界：なぜ境界防御と人のID管理では足りないか

- **攻撃経路が「データ」になった**：EchoLeak や Toxic Agent Flow では、攻撃はメールや Issue の本文として入ってくる。ネットワークの境界を越える不正な通信はなく、境界防御では検知できない
- **実行者が「正規の権限を持つエージェント」になった**：持ち出しを行うのは、認証を通った正規のエージェントである。人を前提にしたID管理（入社・異動・退職に連動した権限付与）の枠外にある
- **エージェントのIDはまだ標準が固まっていない**：NIST NCCoE は2026年2月に、ソフトウェアとAIエージェントのアイデンティティと認可に関するコンセプトペーパーを公開し、識別・認可・監査・否認防止について意見を募った（確認済）
- **国内ガイドラインも同じ方向を示している**：AI事業者ガイドライン第1.2版は、エージェントについて、連携するツールの制限、意図しない操作を防ぐ権限設定、人間の判断を挟む仕組み、データの最小化を求めている（確認済）
- OWASP Top 10 for Agentic Applications 2026 の ASI03「アイデンティティと権限の濫用」も、委任で引き継がれる権限や、権限の高いエージェントに代理で操作させる攻撃（Confused Deputy）を扱っている（項目名は確認済、説明は二次）

## 4. 規制・ガイドラインの整備

| 時期 | 動き | 判定 |
| --- | --- | --- |
| 2023-01-26 | NIST AI RMF 1.0 公開（現在改訂中） | 確認済 |
| 2023年12月 | ISO/IEC 42001:2023（AIマネジメントシステムの国際規格）発行 | 二次（iso.org にアクセスできず） |
| 2024-07-26 | NIST AI 600-1（生成AIプロファイル）公開 | 確認済 |
| 2024-08-01 | EU AI法 発効 | 確認済 |
| 2025-02-02 | EU AI法：禁止行為と AI リテラシー義務の適用開始 | 確認済 |
| 2025-08-02 | EU AI法：汎用AIモデル（GPAI）の義務とガバナンス規定の適用開始 | 確認済 |
| 2025-09-01 | 日本の AI推進法 全面施行（2025-06-04 公布・一部施行） | 確認済 |
| 2025-12-09 | OWASP Top 10 for Agentic Applications 2026 公開 | 確認済 |
| 2026-03-31 | AI事業者ガイドライン 第1.2版 公表 | 確認済 |
| 2026-07-27 | EU AI法の改正（AI Omnibus）発効。高リスクAIの適用を延期 | 確認済 |
| 2026-08-03 | OWASP GenAI LLM Top 10 2026 公開 | 公開は確認済、項目の中身は二次 |
| 2026年8月 | EU AI法：透明性義務の適用開始 | 確認済 |
| 2027-12-02 | EU AI法：高リスクAI（附属書III：雇用・教育・重要インフラ等）の適用開始 | 確認済 |
| 2028-08-02 | EU AI法：高リスクAI（附属書I：規制対象製品に組み込まれるもの）の適用開始 | 確認済 |

**論点**：国内は罰則のないソフトロー（AI推進法とガイドライン）が中心だが、EU と取引のある企業は EU AI法の期日を意識する必要がある。高リスクAIの義務は延期されたものの、準備期間が延びたと捉えるべきである。

---

## 本資料の各章へのつなぎ

| 変化 | 対応する章 |
| --- | --- |
| 利用の拡大、規制の整備 | 1. AIガバナンス（方針と体制を決める） |
| 入力データからの漏えい、出力の誤り | 2. AI利用規定（人に対するルール） |
| BYOAI、シャドーAIによる侵害の増加 | 3. Shadow AI 対策 |
| 攻撃経路がデータになった | 4. AI時代のゼロトラスト |
| 正規の権限を持つエージェントによる持ち出し | 5. AI Identity ガバナンス |

## 使うときの注意

- **ベンダー調査が中心である。** IBM（Ponemon Institute への委託調査）、Microsoft、Gartner の数値は、自社製品の文脈や予測を含む。「〜と報告されている」「〜と予測している」と書き、断定しない
- **「67万ドル高い」は相関であり、因果ではない**
- **IBM の2025年版と2026年版を混ぜない。** 世界平均は2025年版444万ドル、2026年版499万ドル。シャドーAIは2025年版「5組織に1組織」、2026年版43%
- **EU AI法の日付は変わりやすい。** 「2026年8月に高リスク規制が全面適用」は、AI Omnibus の発効（2026-07-27）以降は誤り
- **OWASP LLM Top 10 は2026年版が出ている。** 親ノート第1章の参照先を2026年版に更新する
- 経産省（meti.go.jp）と ISO（iso.org）のページはアクセスが遮断され、直接確認できなかった
- Samsung の件数（「20日間に3件」）、Verizon の72%、白書の日米比較（米国84.8%）は、本文テキストで確認できなかったため採用していない

## 参考リンク

- 総務省『令和8年版 情報通信白書』 <https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121110.html>
- 総務省『令和7年版 情報通信白書』 <https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/html/nd112220.html>
- Microsoft『2025 Work Trend Index』 <https://www.microsoft.com/en-us/worklab/work-trend-index/2025-the-year-the-frontier-firm-is-born>
- Microsoft & LinkedIn『2024 Work Trend Index』 <https://news.microsoft.com/source/2024/05/08/microsoft-and-linkedin-release-the-2024-work-trend-index-on-the-state-of-ai-at-work/>
- Gartner（2025-08-26） <https://www.gartner.com/en/newsroom/press-releases/2025-08-26-gartner-predicts-40-percent-of-enterprise-apps-will-feature-task-specific-ai-agents-by-2026-up-from-less-than-5-percent-in-2025>
- IPA「情報セキュリティ10大脅威 2026」 <https://www.ipa.go.jp/pressrelease/2025/press20260129.html>
- IBM『Cost of a Data Breach 2025』 <https://newsroom.ibm.com/2025-07-30-ibm-report-13-of-organizations-reported-breaches-of-ai-models-or-applications,-97-of-which-reported-lacking-proper-ai-access-controls>
- IBM『Cost of a Data Breach 2026』 <https://www.ibm.com/reports/data-breach>
- Cybersecurity Dive（IBM 2026年版の報道） <https://www.cybersecuritydive.com/news/data-breach-costs-ai-governance-ibm/826463/>
- Verizon『2025 DBIR』Executive Summary <https://www.verizon.com/business/resources/reports/2025-dbir-executive-summary.pdf>
- OWASP Top 10 for LLM Applications 2025 <https://genai.owasp.org/llm-top-10/>
- OWASP LLM06:2025 Excessive Agency <https://genai.owasp.org/llmrisk/llm062025-excessive-agency/>
- OWASP Top 10 for Agentic Applications 2026 <https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/>
- OWASP GenAI LLM Top 10 2026 <https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/>
- Invariant Labs「GitHub MCP Exploited」 <https://invariantlabs.ai/blog/mcp-github-vulnerability>
- NIST NCCoE（エージェントのID・認可） <https://csrc.nist.gov/pubs/other/2026/02/05/accelerating-the-adoption-of-software-and-ai-agent/ipd>
- NIST AI RMF <https://www.nist.gov/itl/ai-risk-management-framework>
- 総務省・経産省「AI事業者ガイドライン 令和7年度更新内容」 <https://www.soumu.go.jp/main_content/001064301.pdf>
- 総務省 AI事業者ガイドライン掲載ページ <https://www.soumu.go.jp/main_sosiki/kenkyu/ai_network/02ryutsu20_04000019.html>
- 内閣府 AI推進法 <https://www8.cao.go.jp/cstp/ai/ai_act/ai_act.html>
- 欧州委員会 AI法 <https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai>
