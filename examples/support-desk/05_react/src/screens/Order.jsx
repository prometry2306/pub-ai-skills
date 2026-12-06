// 要件：FR-001、FR-002、FR-012
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { fetchOrder } from "../api.js";
import { isValidOrderNo, toggleItem } from "../rules.js";
import { useSession } from "../session.jsx";
import Steps from "../components/Steps.jsx";

export default function Order() {
  const { state, update } = useSession();
  const navigate = useNavigate();
  const [orderNo, setOrderNo] = useState(state.order?.orderNo ?? "");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function lookup() {
    setMessage("");
    if (!isValidOrderNo(orderNo)) {
      setMessage("注文番号の形が正しくありません（例：A-20261201-0042）。");
      return;
    }
    setLoading(true);
    const order = await fetchOrder(orderNo.trim());
    setLoading(false);
    if (!order) {
      setMessage("その注文番号は、注文管理システムにありません。");
      update({ order: null, selectedIds: [] });
      return;
    }
    update({ order, selectedIds: [] });
  }

  const { order, selectedIds } = state;

  return (
    <>
      <Steps active={[1, 2]} />
      <h1>注文番号を入れる</h1>
      <label>
        注文番号
        <input type="text" data-testid="order_no" value={orderNo} onChange={(e) => setOrderNo(e.target.value)} placeholder="A-20261201-0042" />
      </label>
      <p className="tag">この例では、固定のダミーデータから商品を呼び出します（A-20261201-0042、A-20261105-0017 が使えます）。</p>
      <button type="button" data-testid="lookup_button" onClick={lookup} disabled={loading}>{loading ? "呼び出し中…" : "商品を呼び出す"}</button>
      {message && <p className="notice" role="alert" data-testid="message">{message}</p>}
      {order && (
        <table data-testid="item_list">
          <thead>
            <tr><th>選択</th><th>商品</th><th>型番</th></tr>
          </thead>
          <tbody>
            {order.items.map((it) => (
              <tr key={it.id}>
                <td>
                  <input
                    type="checkbox"
                    data-testid="item_check"
                    aria-label={`${it.name} を返品の対象にする`}
                    checked={selectedIds.includes(it.id)}
                    onChange={() => update({ selectedIds: toggleItem(selectedIds, it.id) })}
                  />
                </td>
                <td>{it.name}</td>
                <td>{it.model}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <div className="btns">
        <span />
        <button type="button" className="primary" data-testid="next_button" disabled={!order || selectedIds.length === 0} onClick={() => navigate("/reason")}>
          次へ（理由）
        </button>
      </div>
    </>
  );
}
