// 画面設計書 08_screen_spec/s03.yml（S003 内容の確認）から起こした単体試験（v）
// 試験項目の一覧と出典キーは、README.md の「S003 の試験項目マッピング表」。試験名の先頭の ID が、その行
// 「受付を登録する」の動作（act.register）は、設計書が「確認が要る（Q5、Q16）」のため、期待値にしない
// it.fails は、設計書と実装の食い違いが既知の項目。食い違いが直ると、この試験は失敗になり、気づける
import { describe, expect, it } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import Confirm from "../05_react/src/screens/Confirm.jsx";
import { SessionProvider, useSession } from "../05_react/src/session.jsx";

// 氏名の「名前」の部分を、わざと持たせる（設計書：名前は、画面のどこにも表示しない）
const ORDER = {
  orderNo: "A-20261201-0042",
  orderDate: "2026-12-01",
  customer: { surname: "青葉", givenName: "太郎", phoneLast4: "1234", phone: "09012341234" },
  items: [
    { id: "i1", name: "ガラスのマグカップ（青）", model: "MG-0231-B" },
    { id: "i2", name: "木製コースター 4 枚組", model: "CS-1104" },
    { id: "i3", name: "麻のランチョンマット", model: "LM-0870" },
  ],
};

function BackProbe() {
  const { state } = useSession();
  return <p data-testid="page">S002 理由={state.reason} 選択={state.selectedIds.join(",")}</p>;
}

function setup({ selectedIds = ["i1", "i3"], reason = "破損", freeText = "" } = {}) {
  const user = userEvent.setup();
  render(
    <SessionProvider initial={{ order: ORDER, selectedIds, reason, freeText }}>
      <MemoryRouter initialEntries={["/confirm"]}>
        <Routes>
          <Route path="/confirm" element={<Confirm />} />
          <Route path="/reason" element={<BackProbe />} />
        </Routes>
      </MemoryRouter>
    </SessionProvider>,
  );
  return user;
}

describe("S003 表示", () => {
  it("s03-v001 S003-FN-01-01 進行表示は、5 つの段階を、この順に出す", () => {
    setup();
    const labels = within(screen.getByTestId("steps")).getAllByRole("listitem").map((li) => li.textContent);
    expect(labels).toEqual(["1 注文番号", "2 商品", "3 理由", "4 返送方法", "5 確認"]);
  });

  it("s03-v002 S003-FN-01-01 強調するのは、現在の段階（5 確認）だけ", () => {
    setup();
    const current = within(screen.getByTestId("steps")).getAllByRole("listitem").filter((li) => li.getAttribute("aria-current") === "step");
    expect(current.map((li) => li.textContent)).toEqual(["5 確認"]);
  });

  it("s03-v003 S003-FN-02-01 入力された注文番号を出す", () => {
    setup();
    expect(screen.getByTestId("summary_order_no")).toHaveTextContent("A-20261201-0042");
  });

  it("s03-v004 S003-FN-02-02 選んだ商品だけを、商品名と型番で出す", () => {
    setup();
    const text = screen.getByTestId("summary_items").textContent;
    expect(text).toContain("ガラスのマグカップ（青）");
    expect(text).toContain("MG-0231-B");
    expect(text).toContain("麻のランチョンマット");
    expect(text).toContain("LM-0870");
    expect(text).not.toContain("木製コースター");
  });

  it("s03-v005 S003-FN-02-03 理由が「その他」以外のとき、選んだ理由だけを出す", () => {
    setup({ reason: "破損" });
    expect(screen.getByTestId("summary_reason").textContent).toBe("破損");
  });

  it("s03-v006 S003-FN-02-03 理由が「その他」のとき、自由記入の内容を括弧で続ける", () => {
    setup({ reason: "その他", freeText: "色が写真と違う" });
    expect(screen.getByTestId("summary_reason").textContent).toBe("その他（色が写真と違う）");
  });

  it("s03-v007 S003-FN-03-01 お客様の氏名は、苗字だけを「◯◯ 様」の形で出す", () => {
    setup();
    expect(screen.getByTestId("customer_name").textContent).toBe("青葉 様");
  });

  it("s03-v008 S003-FN-03-01 名前（given name）は、画面のどこにも出ない", () => {
    setup();
    expect(document.body.textContent).not.toContain("太郎");
  });

  it("s03-v009 S003-FN-03-02 電話番号は、下四桁だけを出し、それより前の桁は「*」で隠す", () => {
    setup();
    const phone = screen.getByTestId("customer_phone").textContent;
    expect(phone).toMatch(/^\*+1234$/);
    expect(document.body.textContent).not.toContain("0901234");
  });

  it("s03-v010 S003-FN-04-01 「戻る」ボタンの文言", () => {
    setup();
    expect(screen.getByTestId("back_button")).toHaveTextContent("戻る");
  });

  // 設計書：display_items に「受付を登録する」ボタン（register_button）がある。実装は、Q5、Q16 が未解決のため、置いていない
  it.fails("s03-v011 S003-FN-04-02 「受付を登録する」ボタンがある", () => {
    setup();
    expect(screen.getByTestId("register_button")).toHaveTextContent("受付を登録する");
  });
});

describe("S003 操作", () => {
  it("s03-v012 act.back 入力済みの内容を保持して、前の段階（S002）へ移る", async () => {
    const user = setup();
    await user.click(screen.getByTestId("back_button"));
    expect(screen.getByTestId("page")).toHaveTextContent("S002 理由=破損 選択=i1,i3");
  });
});

describe("S003 状態", () => {
  it("s03-v013 initial 入力済みの内容が一覧で出る。個人情報は、苗字と電話の下四桁だけ", () => {
    setup();
    expect(screen.getByTestId("summary_order_no")).toBeInTheDocument();
    expect(screen.getByTestId("summary_items")).toBeInTheDocument();
    expect(screen.getByTestId("summary_reason")).toBeInTheDocument();
    expect(screen.getByTestId("customer_name").textContent).toBe("青葉 様");
    expect(screen.getByTestId("customer_phone").textContent).toMatch(/^\*+1234$/);
    expect(document.body.textContent).not.toContain("太郎");
    expect(document.body.textContent).not.toContain("09012341234");
  });
});
