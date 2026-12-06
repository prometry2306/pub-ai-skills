---
name: react-conventions
description: API の窓口（src/api.js）だけから通信する小さな React 版（React、react-router-dom、Vite、JavaScript）に、画面を足す・直すときの規則。各画面の先頭に元の要件番号を記録し、check.py で、窓口の外の通信・要件番号・依存の変更・純粋な関数のテスト・ビルドを測る。「React で実装して」「この画面を React 化して」と言われ、確定した要件と対象の画面があるときに使う。要件の作成、html モックの作成、デプロイ、依存の追加、TypeScript への移行、UI ライブラリの導入には使わない。
---

# react-conventions — 窓口だけから呼ぶ小さな React 版の規則

対象は、`package.json` と `src/` を持つ、小さな React 版。**基準の実物は、`examples/support-desk/05_react/`（架空の例）。** この文書と実物が食い違ったら、実物を見て、この文書を直す。対象が、この構成と違うとき（TypeScript、状態管理のライブラリ、SSR など）は、止まって報告する。

## 想定する構成

- 技術：React 19、react-router-dom（`HashRouter`）、Vite、JavaScript（`.jsx`、`.js`）。スタイルは、素の css
- `src/main.jsx`：ルートの定義。`src/screens/`：画面。`src/components/`：共通の部品
- `src/api.js`：**API の窓口**。関数はどれも Promise を返す。例では、架空のダミーデータを返す（実 API に替えるときは、この中身だけを替える）
- `src/rules.js` など：画面に依存しない純粋な関数。`src/*.test.mjs`：Node 標準の `node:test`（`node --test src/*.test.mjs`）

## 規則

1. **通信は、`src/api.js` の関数だけから行う。** 画面と部品に、`fetch`、`XMLHttpRequest` などを直接書かない
2. **個人情報（氏名、電話、住所など）を、画面に全部出さない。保存しない。** 要件が許す形（例：苗字だけ、電話は下四桁だけ）に、窓口の返す値を絞る。`localStorage` などに入れない
3. **各画面のファイルの先頭 20 行以内に、元の要件番号を、コメントで記録する**：`// 要件：FR-003、FR-004`。要件にない画面は `// 要件：なし（提案）` と書き、返答でも報告する。画面以外でも、要件に由来するファイルには、同じ形で記録する（`traceability-check` が読む）
4. 画面を足すときは、近い既存の画面を手本にし、`main.jsx` のルートを足す。前の画面を通らずに開かれたときの戻し先（`Guard` など）も、そろえる
5. **依存（`package.json`）を、勝手に足さない。** 要るときは、止まって、理由と候補を報告する（人が決める）
6. 純粋な関数は、`src/<名前>.test.mjs` に、`node:test` でテストを書く。画面の部品のテストの方式は、**未決**。決まるまで、部品は、`vite build` が通ることと、手順つきの確認項目の報告で代える
7. 要件にない機能を足さない。要件で決まっていない値（日数、文面など）は、推測で決めず、設定値として「仮」と明記し、確認が要る点として報告する
8. 頼まれていない範囲で、既存の画面の見た目と動作を変えない。新しい css の部品を足すなら、報告する
9. `node_modules/`、`dist/`、`package-lock.json`、`.env*` は、編集しない
10. コミット、push、デプロイはしない。差分を返し、取り込みは人が決める

## 未決（人が決める。決まるまで、勝手に選ばない）

- 画面の部品のテストの方式（Vitest や Testing Library などを入れるか）
- 型（TypeScript）の導入
- 状態管理の見直し（例は、React の Context だけ）
- 例の仮の値：返品期間の日数（14 日）と起点（注文日）、案内文の文面、戻ったときに入力を残すか（残す）。要件の確認が要る点（Q1、Q8、Q9、Q17）の回答で決まる

## 完成の確認

```bash
.claude/skills/react-conventions/check.py <React 版のフォルダ> [--screens src/screens/X.jsx ...] [--baseline <元の package.json>] [--build]
```

- `src/` に、窓口の外の通信（`fetch`、`XMLHttpRequest`、`WebSocket` など）、`dangerouslySetInnerHTML`、`eval(`、ブラウザへの保存がない（コメントは除いて調べる）
- 画面（省略すると `src/screens/*.jsx` すべて）の先頭に、`// 要件：…` がある
- `package.json` の依存が、基準から変わっていない（基準は `--baseline`、省略すると git の HEAD。git 管理外で `--baseline` もないときは、この検査を省くと表示する）
- 関数を持つ `src/<名前>.js` に、`src/<名前>.test.mjs` がある。`node --test` が通る
- `--build` を付けると、`npx vite build` が通る（`node_modules` が要る）

終了コード：0（指摘なし）、1（指摘あり）、2（使い方の誤り）。**ブラウザでの見た目と動作は、機械で測れない。** 見ていない点は、返答に書く。

## 関連

- 説明：[README](README.md)。実物：`examples/support-desk/05_react/`
- 追跡の検査：`traceability-check`（`--react <フォルダ>` に `src/` を指す）
