// 要件：FR-003、FR-004、FR-005、FR-006、FR-012、FR-013
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { fetchSettings } from "../api.js";
import { DEMO_TODAY, PERIOD_STARTS_FROM } from "../config.js";
import { REASONS, canWriteFreeText, guideFor, isPastReturnPeriod } from "../rules.js";
import { useSession } from "../session.jsx";
import Steps from "../components/Steps.jsx";

export default function Reason() {
  const { state, update } = useSession();
  const navigate = useNavigate();
  const [periodDays, setPeriodDays] = useState(null);

  useEffect(() => {
    fetchSettings().then((s) => setPeriodDays(s.returnPeriodDays));
  }, []);

  const { order, reason, freeText } = state;
  const overdue = periodDays !== null && isPastReturnPeriod(order[PERIOD_STARTS_FROM], DEMO_TODAY, periodDays);

  return (
    <>
      <Steps active={[3, 4]} />
      <h1>返品の理由と返送方法</h1>
      {overdue && (
        <div className="notice" role="status" data-testid="overdue_notice">
          返品できる期間（{periodDays} 日。仮）を過ぎています。
        </div>
      )}
      <fieldset data-testid="reason">
        <legend>返品の理由</legend>
        {REASONS.map((r) => (
          <label key={r} className="radio">
            <input type="radio" name="reason" value={r} checked={reason === r} onChange={() => update({ reason: r, freeText: canWriteFreeText(r) ? freeText : "" })} />
            {r}
          </label>
        ))}
      </fieldset>
      <label>
        「その他」のときだけ書く
        <textarea
          data-testid="reason_other"
          rows={2}
          value={freeText}
          disabled={!canWriteFreeText(reason)}
          placeholder="理由が「その他」のときだけ入力できます"
          onChange={(e) => update({ freeText: e.target.value })}
        />
      </label>
      {reason && (
        <div className="guide" data-testid="return_guide">
          <strong>返送方法の案内（理由が「{reason}」のとき）</strong>
          <br />
          <span data-testid="guide_text">{guideFor(reason)}</span>
          <br />
          <span className="tag">※案内文の文面は、確認が要る点（Q8）。この例の文面は、仮のものです。</span>
        </div>
      )}
      <div className="btns">
        <button type="button" data-testid="back_button" onClick={() => navigate("/")}>戻る</button>
        <button type="button" data-testid="next_button" className="primary" disabled={!reason} onClick={() => navigate("/confirm")}>次へ（確認）</button>
      </div>
    </>
  );
}
