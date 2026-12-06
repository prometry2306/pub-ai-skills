// 要件：FR-012、FR-013、NFR-001、NFR-002
// 個人情報は、苗字と電話の下四桁だけを出す。登録（受付番号の採番。FR-011）は、この例では実装しない
import { useNavigate } from "react-router-dom";
import { guideFor } from "../rules.js";
import { useSession } from "../session.jsx";
import Steps from "../components/Steps.jsx";

export default function Confirm() {
  const { state } = useSession();
  const navigate = useNavigate();
  const { order, selectedIds, reason, freeText } = state;
  const items = order.items.filter((it) => selectedIds.includes(it.id));

  return (
    <>
      <Steps active={[5]} />
      <h1>内容の確認</h1>
      <table>
        <tbody>
          <tr><th>注文番号</th><td data-testid="summary_order_no">{order.orderNo}</td></tr>
          <tr><th>商品</th><td data-testid="summary_items">{items.map((it) => `${it.name} ${it.model}`).join("、")}</td></tr>
          <tr><th>理由</th><td data-testid="summary_reason">{reason}{freeText ? `（${freeText}）` : ""}</td></tr>
          <tr><th>返送方法の案内</th><td>{guideFor(reason)}</td></tr>
          <tr>
            <th>お客様</th>
            <td>
              <span data-testid="customer_name">{order.customer.surname} 様</span>（電話：<span className="mask" data-testid="customer_phone">******{order.customer.phoneLast4}</span>）
            </td>
          </tr>
        </tbody>
      </table>
      <p className="tag">受付の登録と、受付番号の採番（FR-011）は、確認が要る点（Q5、Q16）が未解決のため、この例では実装していません。</p>
      <div className="btns">
        <button type="button" data-testid="back_button" onClick={() => navigate("/reason")}>戻る</button>
        <span />
      </div>
    </>
  );
}
