# 05_react — 返品・交換の受付画面の、小さな React 版（架空の例）

`03_requirements_approved.md` の要件と、`04_mock/` の画面から作った、小さな React 版。`react-conventions` スキルの基準の実物。**架空の店の例で、実在の店、システムとは関係ない。**

## 範囲

| 画面 | ファイル | 要件 |
|---|---|---|
| 注文番号と商品の選択 | `src/screens/Order.jsx` | FR-001、FR-002、FR-012 |
| 理由と返送方法の案内 | `src/screens/Reason.jsx` | FR-003、FR-004、FR-005、FR-006、FR-012、FR-013 |
| 確認 | `src/screens/Confirm.jsx` | FR-012、FR-013、NFR-001、NFR-002 |

- 実装していない：FR-007（設定の画面）、FR-008（過去の問い合わせ）、FR-009（文字の大きさ）、FR-010（在庫）、FR-011（受付番号と登録）、NFR-003（権限）、NFR-004（運用の目標）。モックにあっても、範囲外とした
- 4 つ目の段階（返送方法）は、理由の画面の中の案内文で表す（返送方法を選ぶ操作は、要件にない）
- 「次へ」は、商品を 1 件以上選ぶまで、理由を選ぶまで、押せない（要件にはない、進行の制御。要件の確認が要る）

## 仮の値（要件で未決。推測で決めていない）

`src/config.js` と `src/rules.js` に、「仮」と明記した。

| 値 | 仮の内容 | 要件の確認が要る点 |
|---|---|---|
| 返品できる期間の日数 | 14 日 | Q1 |
| 期間の起点 | 注文日 | Q9 |
| 案内文の文面 | 理由ごとに 3 種類の仮の文面 | Q8 |
| 戻ったときの入力 | 残す | Q17 |
| 「今日」の日付 | 2026-12-06 に固定（例を、いつ開いても同じにするため） | — |

## 個人情報

窓口（`src/api.js`）のダミーデータは、苗字と電話の下四桁だけを持つ（NFR-001、NFR-002）。ブラウザへの保存は、しない。

## 動かし方

```bash
npm install
npm test            # node --test src/*.test.mjs
npm run dev         # 開発サーバー
npm run build && npm run preview   # dist を開く。file:// では、module の読み込みが止まるため開けない
```

使える注文番号：`A-20261201-0042`（期間内。商品 3 件）、`A-20261105-0017`（期間超過。商品 1 件）。

## 構成

`src/api.js`（窓口。ダミーデータを返す Promise）、`src/rules.js`（純粋な関数）、`src/rules.test.mjs`（テスト）、`src/session.jsx`（入力の状態）、`src/screens/`、`src/components/`。依存は、react、react-dom、react-router-dom、vite、@vitejs/plugin-react だけ。

## 確認の記録

`skills/react-conventions/README.md` の「動作確認」を参照。
