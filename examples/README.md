# examples — 架空の案件の、通しの例

架空の通販会社「あおば雑貨店」の、**返品・交換の電話受付を支える画面**を題材に、このリポジトリのスキルとエージェントを、入力から出力まで通した例です。実在の会社、人物、案件とは関係がありません。

## 流れ

| 段階 | ファイル | 作ったもの | 使ったスキル、エージェント |
|---|---|---|---|
| 1 | [01_transcript.md](support-desk/01_transcript.md) | 打ち合わせの文字起こし（架空。誤変換と、食い違う発言を、わざと入れている） | （人が作成） |
| 2 | [02_requests.md](support-desk/02_requests.md) | 要望一覧（14 件、確認が要る点 7 件）。状態は「案（未承認）」 | `requirements-elicitation` |
| 2.5 | [02_requests_approved.md](support-desk/02_requests_approved.md) | 上の写しで、状態だけを「承認済み（例のための仮の承認）」にしたもの。次の段階の入力 | （人の承認の代わり。仮） |
| 3 | [03_requirements.md](support-desk/03_requirements.md) | 機能要件 13 件、非機能要件 4 件、確認が要る点 17 件。状態は「案（未承認）」 | `requirements-spec`、`requirements-writer` |
| 3.5 | [03_requirements_approved.md](support-desk/03_requirements_approved.md) | 上の写しで、状態だけを「承認済み（仮）」にしたもの。モック、追跡の入力 | （人の承認の代わり。仮） |
| 4 | [04_mock/](support-desk/04_mock/index.html) | html モック（5 画面。各画面に要件番号を記録） | （手作業。下の注を参照） |
| 4.5 | [05_react/](support-desk/05_react/README.md) | 小さな React 版（3 画面、テスト 7 件）。API は窓口（`api.js`）だけから呼ぶ | `react-conventions` |
| 4.6 | [08_screen_spec/](support-desk/08_screen_spec/s02.yml) | 画面設計書 3 枚（S001 商品の選択、S002 理由と返送方法、S003 確認）。S002 の点検で矛盾 3 件が出た（直していない）。3 枚とも ID の監査は通した | `screen-spec-review`、`screen-autotest` |
| 4.7 | [09_autotest/](support-desk/09_autotest/README.md) | S001〜S003 の単体試験（vitest、54 項目）と、S002 の画面遷移（playwright、1 項目）。マッピング表、カバレッジ（100%、75%、90.9%）、設計書の観点チェック。通過 56、設計書と実装の既知の食い違い 5 | `screen-autotest` |
| 4.8 | [10_agent_run/](support-desk/10_agent_run/README.md) | エージェントが、スキルの規則で画面を足した実行例（汎用 1 回、登録された `react-builder` 3 回、`mock-builder` 2 回）。差分（patch）、私の再検査、3 回の差（保存の有無）、限界 | `react-conventions`、`agents/react-builder.md` |
| 5 | [05_trace_report.txt](support-desk/05_trace_report.txt) | 要望から、モック、React までの追跡の検査結果（`--matrix`、React 込み） | `traceability-check` |
| 6 | [06_eval_summary.md](support-desk/06_eval_summary.md) | 段階 2 を、同じ入力で 3 回動かした結果 | `skill-eval` |
| 7 | [07_deck.html](support-desk/07_deck.html) | 要件を説明する資料（slide html） | `slide-html`、`slide-builder` |

## 見どころ

- **機械の検査（`check.py`）が、各段階にある。** 要望は、引用が原文にあるかまで測る。要件は、要望との紐づけ、曖昧語、受け入れ条件を測る
- **決められないことを、決めずに残している。** 返品期間の日数は、発言が食い違うため、数値を作らず、「確認が要る点」に残した。モックにも、日数を書いていない
- **承認は、人の仕事。** 要望と要件の「承認済み」は、この例のための**仮の承認**（ファイルの冒頭に明記。`check.py` が「承認済み」を指摘するため、未承認の版と、仮承認の版を、別のファイルにした）。実際の運用では、人が確認して書き換える
- **ぶれを測っている。** 同じ入力で 3 回動かすと、要望の件数が 13〜16 件でぶれた

## 限界（確認していないこと）

- モックは、**手作業で作った**（`mock-conventions` の規則に合わせて検査は通るが、そのスキルで画面を足す動きは、実行していない）。ブラウザで表示を確認したのは、1 画面（理由と返送方法）だけ
- React 版は、小さな例（3 画面）が `support-desk/05_react/` にある（FR-001〜006、012、013）。追跡の検査（`--react`）は、指摘 0 件、報告 4 件（FR-010、NFR-003、NFR-004 が、モックにも React にも記録がない。モックの目次への提案 1 件）。ブラウザでの確認は、狭い画面で 1 回だけ
- 意味の正しさ（要望が、会話の意味と合っているか、要件が、要望の意味を変えていないか）は、機械では測れない。人の読み返しが要る。この例では、作者が一部を確認したにとどまる
- `skill-eval` は、3 回だけ。傾向と言える数ではない
- 文字起こしは、人が作った架空の会話。実際の音声認識の誤りの分布とは違う
