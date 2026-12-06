// 要件：FR-012
// 受付の 5 つの段階を、この順に出す。この例では、1〜2 を商品の画面、3〜4 を理由の画面、5 を確認の画面に置く
const STEPS = ["1 注文番号", "2 商品", "3 理由", "4 返送方法", "5 確認"];

export default function Steps({ active }) {
  return (
    <ol className="steps" data-testid="steps" aria-label="受付の段階">
      {STEPS.map((label, i) => (
        <li key={label} className={active.includes(i + 1) ? "on" : ""} aria-current={active.includes(i + 1) ? "step" : undefined}>
          {label}
        </li>
      ))}
    </ol>
  );
}
