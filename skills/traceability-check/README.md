# traceability-check — 要望から React までの追跡

## 何をするスキルか

要望（R-xxx）→ 要件（FR/NFR-xxx）→ モック → React が、番号でつながっているかを、層をまたいで測ります（`check.py`、読み取りのみ）。

## 役割の切り分け

| スキル | 見るもの |
|---|---|
| requirements-spec の `check.py` | 要件の中（根拠、曖昧語、受け入れ条件） |
| mock-conventions の `check.py` | モックの中（読み込み、版、要件番号の記録の有無） |
| react-conventions の `check.py` | React の中（fetch、要件番号の記録の有無、ビルド） |
| **traceability-check** | 層のあいだ（消えた要望、孤立した番号、承認前の実装、未着手の要件） |

## 動作確認（2026-12-06）

試験用の小さな資料（スクラッチに作った要望 3 件、要件 3 件、モック 3 画面、React 1 ファイル）で確認した。

| 場合 | 結果 |
|---|---|
| 正しくつながっている資料 | 指摘 0 件、報告 2 件（未着手、提案）。終了コード 0 |
| 壊した資料（根拠が架空、要望が消える、未承認の要件を使う、孤立した番号、記録のない画面） | E1〜E5 が出て、終了コード 1 |

**通しの例**：架空の案件（[examples/support-desk/](../../examples/README.md)）で動かした。要望 14 件、要件 17 件、モック 5 画面（記録 18 件）、React 3 画面と部品（記録 30 件）で、指摘 0 件、報告 4 件（未着手の要件 3 件、提案 1 件）。出力は `05_trace_report.txt`（`--matrix` つき）。React の記録は、画面のほか `api.js` などの先頭のコメントも数える（このスキルが `--react` 配下の全 js を読むため）。`node_modules`、`dist`、設定ファイル（`vite.config.js` など）は数えない（別のフォルダへのコピー試験で、設定ファイルが「記録がない」と指摘されたため、除外した）。

## 限界

- 記録の書式は、各層のスキルに合わせている。書式が変わったら、`check.py` を直す
- 記録が、書いてあるかしか見ない。中身（画面が要件を満たすか）は、見ない
- React は、先頭 20 行の `// 要件：` だけを読む。テスト、型定義のファイルは、対象にしない
- 要件の表は、`| FR-001 | … |` の形だけを読む。列の順は、「ID、要件、根拠、受け入れ条件、状態」を前提にする

## 使い方

SKILL.md を参照。`.claude/settings.json` に、`Bash(.claude/skills/traceability-check/check.py *)` の許可を足すと、`-p` でも動く（人が足す）。

## 関連

- [requirements-spec](../requirements-spec/README.md)、[mock-conventions](../mock-conventions/README.md)、[react-conventions](../react-conventions/README.md)
