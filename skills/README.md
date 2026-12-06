# skills — スキル

Claude Code で使うスキルです。**分類のフォルダは作らず、`skills/<名前>/` に平らに置いています**（Claude Code は、`.claude/skills/<名前>/SKILL.md` の形で探すため）。分類は、この表で示します。

## 一覧

| 分類 | スキル | 入力 → 出力 | 機械の検査 | 確認の状況 |
|---|---|---|---|---|
| 上流 | [requirements-elicitation](requirements-elicitation/README.md) | 文字起こし → 要望一覧（R-001、原文の引用つき） | `check.py` | 通しの例で動作確認。同じ入力で 3 回（件数がぶれた） |
| 上流 | [requirements-spec](requirements-spec/README.md) | 承認済みの要望 → 要件（FR-001、受け入れ条件） | `check.py` | 通しの例で動作確認。1 回 |
| 上流 | [traceability-check](traceability-check/README.md) | 要望、要件、モック → 抜けと孤立の報告 | `check.py` | 通しの例で動作確認 |
| 設計 | [grilling](grilling/README.md) | 設計、計画 → 尋問による絞り込み | なし | MIT の原典の派生。適用の実例は README |
| 設計 | [screen-spec-review](screen-spec-review/README.md) | 画面設計書（YAML）→ 指摘表（重大度、該当 ID つき） | 手順の表（M1〜M9） | 架空の例の画面 1 枚で 1 回（指摘 24 件）。矛盾 3 件は、観点チェックで見つかった |
| 設計 | [screen-autotest](screen-autotest/README.md) | 画面設計書 → 試験項目、採番、カバレッジ表 | 参照スクリプト（YAML を読む） | 架空の例の 3 画面で、試験コード（vitest、54 項目）まで通した（通過 56、設計書と実装の食い違い 5、カバレッジ 100%、75%、90.9%）。playwright は、画面遷移の 1 本 |
| 実装 | [mock-conventions](mock-conventions/README.md) | 要件、既存のモック → 画面を足した html モック（要件番号の記録つき） | `check.py` | 架空の例のモックで 0 件。壊したコピーで検出を確認。ブラウザの見た目は未確認 |
| 実装 | [react-conventions](react-conventions/README.md) | 要件、確認済みのモック → React の画面（窓口だけから API を呼ぶ） | `check.py` | 架空の例の React 版（3 画面）で、テスト 7 件、ビルド成功、0 件。1 回、小さな例 |
| 資料 | [slide-html](slide-html/README.md) | md → 1 ファイル完結の slide html | `check.py`、`embed_image.py` | 通しの例の資料で確認 |
| 資料 | [pptx-build](pptx-build/README.md) | md → pptx（会社のテンプレート上に） | `check.py` | 実物で確認。PowerPoint 本体での表示は未確認 |
| 資料 | [deck-review](deck-review/README.md) | 既存の資料 → 縦読みと点検 | `check.py` | 通しの例と実物で確認。提案までの手順全体は未確認 |
| 運用 | [appsec-checklist](appsec-checklist/README.md) | コード、設計、API、LLM アプリ → 年版つきの観点 ID と根拠つきの指摘表（公式の OWASP のものではない） | `check.py`（`scan`、`report`） | 小さな架空のサンプル 1 つで確認（1 回）。実際のアプリでは未確認 |
| 運用 | [safe-aws-operation](safe-aws-operation/README.md) | AWS の操作 → アカウントの確認、区分ごとの確認、秘密を出さない | `check_account.py` | 偽の `aws` と、実際の AWS（読み取りのみ、アクセスキー 1 種類）で動作確認。**書き込みの区分、SSO は未確認** |
| メタ | [skill-eval](skill-eval/README.md) | スキル → N 回の実行の通過率、時間、費用、件数のぶれ | `run_eval.py` | 通しの例で 3 回。傾向と言える数ではない |
| メタ | [instruction-md-review](instruction-md-review/README.md) | 指示用 md → 判定表（削る、具体化する） | `check.py` | 静的な検査は確認。手順全体は未実行 |

## まだ収録していないもの

| スキル | 理由 |
|---|---|
| skill-packaging | このリポジトリの運用（登録、索引）に結びついている。汎用化が要る |
| web-motion-vocabulary | 有効性とライセンスの確認が済むまで、入れない（[NOTICE.md](../NOTICE.md)） |

## 導入のしかた

1. 使いたいスキルの `skills/<名前>/` を、自分のプロジェクトの `.claude/skills/<名前>/` に、フォルダごとコピーする
2. `check.py` を、`-p`（非対話）で動かすときは、`.claude/settings.json` の `permissions.allow` に、`Bash(.claude/skills/<名前>/check.py *)` の許可を足す
3. 組み合わせで使うスキル（`requirements-elicitation` → `requirements-spec` など）は、README の「流れの中の位置」を参照

エージェント（`agents/`）は、`skills:` で、これらのスキルを読み込みます。
