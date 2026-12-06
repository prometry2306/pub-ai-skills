# react-conventions

API の窓口（`src/api.js`）だけから通信する、小さな React 版に、画面を足す・直すときの規則と、機械の検査です。

## 何をするスキルか

- 規則（`SKILL.md`）：通信は窓口だけから、個人情報を出さない・保存しない、先頭に要件番号、依存を勝手に足さない、純粋な関数のテスト、要件にない機能を足さない、コミット・push・デプロイをしない
- 検査（`check.py`）：窓口の外の通信、画面ごとの要件番号、依存の変更、関数のテストの有無、`node --test`、（任意で）`vite build` を測る
- 基準の実物：[examples/support-desk/05_react/](../../examples/support-desk/05_react/README.md)（架空の例。画面 3 つ）

## 役割の切り分け

| 関連 | 分担 |
|---|---|
| `react-builder`（エージェント） | このスキルを読み込んで、実際に画面を足す |
| `requirements-spec` | 要件（FR-xxx）を書く。このスキルは、要件を作らない |
| `mock-conventions` | html モックを作る。このスキルは、React 専用 |
| `traceability-check` | 要件番号の記録を、層をまたいで読む。このスキルは、記録を書く側（`--react` に `src/` を指す） |

## 使う場面 / 使わない場面

- 使う：確定した要件と、対象の画面があり、窓口だけから通信する React 版に、画面を足す・直すとき
- 使わない：要件の作成、html モックの作成、デプロイ、依存の追加、TypeScript への移行、UI ライブラリの導入、構成が大きく違う React 版（その場合は、規則を、人が決めて書き換える）

## 使い方

```bash
.claude/skills/react-conventions/check.py <React 版のフォルダ> [--screens src/screens/X.jsx ...] [--baseline <元の package.json>] [--build]
```

- 通常は、`react-builder` に、React 版のパス、要件の md のパス、対象の画面を渡して作らせる
- 依存の変更は、`--baseline` で指した `package.json`、省略すると git の HEAD と比べる。git 管理外で `--baseline` もないときは、「検査は省略」と表示する（指摘 0 件でも、依存が変わっていないことは確かめていない）
- 終了コード：0（指摘なし）、1（指摘あり）、2（使い方の誤り）
- `-p`（非対話）で動かすときは、`permissions.allow` に `Bash(.claude/skills/react-conventions/check.py *)` が要る

## 動作確認（2026-12-06）

架空の例 `examples/support-desk/05_react/` で、1 回だけ。作業は、スクラッチのコピーで行い（`npm install`、ビルドとも）、公開用のフォルダには `node_modules`、`dist` を作っていない。

| 項目 | 結果 |
|---|---|
| `node --test src/*.test.mjs` | 7 件、7 件成功 |
| `npx vite build` | 成功（31 モジュール、js 265.70 kB。vite 8.4.1） |
| `check.py <コピー> --build` | 指摘 0 件、終了コード 0（依存の検査は、git 管理外のため省略と表示） |
| `traceability-check`（`--react 05_react/src`、例の要望・要件・モック） | 指摘 0 件、報告 3 件（FR-010、NFR-003、NFR-004 が未着手。想定内） |
| 壊したコピー：画面に `fetch` を混ぜた | `check.py` が 1 件指摘（Order.jsx）、終了コード 1 |
| 壊したコピー：画面の要件コメントを削除した | 1 件指摘（Reason.jsx）、終了コード 1 |
| 壊したコピー：`package.json` に `axios` を足した（`--baseline` で比較） | 1 件指摘、終了コード 1 |
| 壊したコピー：`localStorage` を足した | 1 件指摘（session.jsx）、終了コード 1 |
| 壊したコピー：`rules.test.mjs` を削除した | 1 件指摘（rules.js にテストがない）、終了コード 1 |
| git のコピーで、`axios` を足した（HEAD との比較） | 1 件指摘、終了コード 1。足さない版は 0 件 |
| 引数なし、存在しないフォルダ、知らない引数 | 終了コード 2 |

ブラウザ（Browser pane、dist を `python3 -m http.server` で配信して http で開いた）で、次を目で確かめた：注文番号の入力と商品の呼び出し、商品の選択、期間超過の表示（A-20261105-0017）、理由が「その他」のときだけ自由記入が入力できること、案内文（仮）の表示、確認の画面に苗字と電話の下四桁だけが出ること、戻る操作で入力が残ること、注文を呼び出す前に確認の URL を開くと最初の画面へ戻ること。

## 限界

- 例は、小さな 1 つ（画面 3 つ、純粋な関数 7 件のテスト）で、結果は 1 回。ほかの React 版への当てはまりは、未確認
- ブラウザでの見た目は、狭い画面（約 400 px 幅）の 1 回の目視だけ。広い画面、ほかのブラウザ、文字の大きさ、アクセシビリティは、未確認。**見た目と動作は、機械で測れない**
- `file://` で `dist/index.html` を直接開く動作は、確かめていない（Vite の標準の出力は module の読み込みで止まる想定。http で開く）
- 画面の部品のテストの方式は、未決。部品は、`vite build` と目視で代える
- `check.py` は、文字列の照合で、構文は読まない。コメントの除去も簡易で、文字列の中の `//` を含む行は、誤って切ることがある。窓口を使わない通信は、見つけた形（`fetch`、`XMLHttpRequest`、`WebSocket`、`EventSource`、`sendBeacon`）だけ。`axios` などは、依存の検査で止める
- 規則は、例の実物から書き起こしたもので、人が決めた標準ではない。`react-builder` が、このスキルで画面を足す動きは、この例では実行していない
- 例の仮の値（日数、文面、起点）は、要件の確認が要る点のまま。決める資料は、この例にない

## 関連

- `agents/react-builder.md`
- [examples/support-desk/05_react/](../../examples/support-desk/05_react/README.md)

## 注意

- `check.py` は、対象の React 版のテストとビルド（`node --test`、`vite build`）を実行します。信頼できるコードにだけ使ってください。依存のインストールは、人が行います。

## ライセンス

MIT（リポジトリの [LICENSE](../../LICENSE)）。
