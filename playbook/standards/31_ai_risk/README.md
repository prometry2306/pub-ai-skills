# AIリスクアセスメント ナレッジ

AIを組み込むシステム・サービスについて、リスクを評価し、対策を決め、運用で見続けるための判断基準集。
特定案件の評価結果は置かず、**次の案件でそのまま使える型と判断基準**だけを収録する。

## 収録ドキュメント

| ファイル | 内容 |
|---|---|
| [`01_assessment_flow.md`](01_assessment_flow.md) | 全体像。リスクベースの流れ、2軸構造（リスク観点×管理観点）、提出物、再評価のタイミング |
| [`02_risk_viewpoints.md`](02_risk_viewpoints.md) | リスク観点（7観点・11観点）と、各観点で見ること。AIリスク管理の11観点との対応 |
| [`03_risk_judgement.md`](03_risk_judgement.md) | High／Medium／Low の判定方針（固有リスク、スクリーニング因子、自動 High） |
| [`04_requirement_checklists.md`](04_requirement_checklists.md) | AIセーフティ要件・モニタリング要件チェックリストの構成と、「対象外」「対応済」の判断基準 |
| [`05_assessment_record.md`](05_assessment_record.md) | 評価記録の書き方（理由の型、根拠資料の示し方）と、評価が甘くなる落とし穴 |

## 読む順

1. 全体像をつかむ → `01`
2. 何を評価するか → `02`、どの水準で判定するか → `03`
3. 対策の実施状況を確認する → `04`
4. 記録を残す・レビューする → `05`

## 出典と注意

- 管理観点は、AISI「AIセーフティに関する評価観点ガイド」（第1.10版、2025-03-28 改訂）を土台にしている。
  最新版・正式な観点名は [公式ページ](https://aisi.go.jp/effort/effort_framework/guide_to_evaluation_perspective_on_ai_safety) で確認すること。
- 7観点・H/M/L判定の方針は、下記の調査ノートの整理に基づく方針であり、**運用を通じて基準を見直していく前提**のもの。
- 関連する既存ナレッジ：[`../30_security/diagnosis_checklist.md`](../30_security/diagnosis_checklist.md) §9（AI機能を含む場合の追加項目）、
  [AIセキュリティガバナンス調査](../ai-guideline/0923_ai-security-governance_00_intro.md)
