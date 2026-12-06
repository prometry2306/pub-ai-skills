// 画面設計書 08_screen_spec/s02.yml（S002 返品の理由と返送方法）から起こした単体試験（v）
// 試験項目の一覧と出典キーは、README.md の「試験項目マッピング表」。試験名の先頭の ID が、その行
// 期待値は、設計書の値をそのまま使う。「確認が要る」の行は、期待値にしない（README の「未割当」）
// it.fails は、設計書と実装の食い違いが既知の項目。食い違いが直ると、この試験は失敗になり、気づける
import { describe, expect, it, vi } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import Reason from "../05_react/src/screens/Reason.jsx";
import { SessionProvider } from "../05_react/src/session.jsx";

// 設定の窓口だけを差し替える（期間 14 日。今日は config.js の DEMO_TODAY = 2026-12-06）
vi.mock("../05_react/src/api.js", () => ({ fetchSettings: () => Promise.resolve({ returnPeriodDays: 14 }) }));

const ORDER_IN_PERIOD = { orderNo: "A-20261201-0042", orderDate: "2026-12-01", customer: { surname: "青葉", phoneLast4: "1234" }, items: [] };
const ORDER_OVERDUE = { ...ORDER_IN_PERIOD, orderNo: "A-20261101-0001", orderDate: "2026-11-01" };

function setup({ order = ORDER_IN_PERIOD, reason = null, freeText = "" } = {}) {
  const user = userEvent.setup();
  render(
    <SessionProvider initial={{ order, selectedIds: [], reason, freeText }}>
      <MemoryRouter initialEntries={["/reason"]}>
        <Routes>
          <Route path="/" element={<p data-testid="page">S001</p>} />
          <Route path="/reason" element={<Reason />} />
          <Route path="/confirm" element={<p data-testid="page">S003</p>} />
        </Routes>
      </MemoryRouter>
    </SessionProvider>,
  );
  return user;
}
const radio = (name) => within(screen.getByTestId("reason")).getByRole("radio", { name });

describe("S002 表示", () => {
  it("s02-v001 S002-FN-01-01 進行表示は、5 つの段階を、この順に出す", () => {
    setup();
    const labels = within(screen.getByTestId("steps")).getAllByRole("listitem").map((li) => li.textContent);
    expect(labels).toEqual(["1 注文番号", "2 商品", "3 理由", "4 返送方法", "5 確認"]);
  });

  // 設計書：現在の段階（3 理由）だけを強調。実装は、3 と 4 の両方を強調する（この画面が 2 段階ぶんを持つため）
  it.fails("s02-v002 S002-FN-01-01 強調するのは、現在の段階（3 理由）だけ", () => {
    setup();
    const current = within(screen.getByTestId("steps")).getAllByRole("listitem").filter((li) => li.getAttribute("aria-current") === "step");
    expect(current.map((li) => li.textContent)).toEqual(["3 理由"]);
  });

  it("s02-v003 S002-FN-02-01 期間内のとき、期間超過のお知らせは出ない", async () => {
    setup();
    await screen.findByRole("heading", { name: "返品の理由と返送方法" });
    await new Promise((r) => setTimeout(r, 0)); // 設定の読み込みを待つ
    expect(screen.queryByTestId("overdue_notice")).not.toBeInTheDocument();
  });

  it("s02-v004 S002-FN-02-01 期間を過ぎたとき、お知らせが出る", async () => {
    setup({ order: ORDER_OVERDUE });
    expect(await screen.findByTestId("overdue_notice")).toBeInTheDocument();
  });

  // 設計書の文言は「返品できる期間を過ぎています」。実装は日数（仮）を挟んでいる
  it.fails("s02-v005 MSG-002 お知らせの文言は、設計書のとおり", async () => {
    setup({ order: ORDER_OVERDUE });
    expect((await screen.findByTestId("overdue_notice")).textContent).toContain("返品できる期間を過ぎています");
  });

  it("s02-v006 S002-FN-03-01 理由は 5 択で、既定値がない", () => {
    setup();
    const names = within(screen.getByTestId("reason")).getAllByRole("radio").map((r) => r.parentElement.textContent.trim());
    expect(names).toEqual(["サイズ違い", "イメージ違い", "破損", "誤配送", "その他"]);
    for (const r of within(screen.getByTestId("reason")).getAllByRole("radio")) expect(r).not.toBeChecked();
  });

  it("s02-v007 S002-FN-03-02 理由が「その他」のとき、自由記入を入力できる", () => {
    setup({ reason: "その他" });
    expect(screen.getByTestId("reason_other")).toBeEnabled();
  });

  it.each(["サイズ違い", "イメージ違い", "破損", "誤配送"])("s02-v008 S002-FN-03-02 理由が「%s」のとき、自由記入を入力できない", (reason) => {
    setup({ reason });
    expect(screen.getByTestId("reason_other")).toBeDisabled();
  });

  it("s02-v009 S002-FN-04-01 理由が未選択のとき、返送方法の案内は出ない", () => {
    setup();
    expect(screen.queryByTestId("return_guide")).not.toBeInTheDocument();
  });

  it("s02-v010 S002-FN-04-01 理由を選ぶと、返送方法の案内が出る", async () => {
    const user = setup();
    await user.click(radio("破損"));
    expect(screen.getByTestId("return_guide")).toBeInTheDocument();
  });

  // reference_tables: return_guide#3（破損）。#1、#2、#4、#5 は「確認が要る（Q8）」のため、期待値にしない
  // 設計書の文は、先頭に「【仮】」がない。実装は、仮の文面であることを示すため、先頭に付けている（文字単位で一致させるので、食い違い）
  it.fails("s02-v011 return_guide#3 理由が「破損」のとき、案内文は設計書のとおり", () => {
    setup({ reason: "破損" });
    expect(screen.getByTestId("guide_text").textContent).toBe("送料は当店が負担します。着払いか、集荷のどちらかをご案内します。");
  });

  it("s02-v012 S002-FN-05-02 理由が未選択のとき、「次へ（確認）」は押せない", () => {
    setup();
    expect(screen.getByTestId("next_button")).toBeDisabled();
  });

  it("s02-v013 S002-FN-05-02 理由を選ぶと、「次へ（確認）」が押せる", async () => {
    const user = setup();
    await user.click(radio("破損"));
    expect(screen.getByTestId("next_button")).toBeEnabled();
  });

  it("s02-v014 S002-FN-05-01 「戻る」ボタンの文言", () => {
    setup();
    expect(screen.getByTestId("back_button")).toHaveTextContent("戻る");
  });

  // 設計書：全画面共通の「文字の大きさ」（小／中／大）。この例の React 版には、まだない
  it.fails("s02-v015 S002-FN-06-01 文字の大きさのボタン群（小／中／大）がある", () => {
    setup();
    expect(screen.getAllByRole("button").map((b) => b.textContent)).toEqual(expect.arrayContaining(["小", "中", "大"]));
  });
});

describe("S002 操作", () => {
  it("s02-v016 act.back 「戻る」で、前の段階（S001）へ移る", async () => {
    const user = setup({ reason: "破損" });
    await user.click(screen.getByTestId("back_button"));
    expect(screen.getByTestId("page")).toHaveTextContent("S001");
  });

  it("s02-v017 act.next 理由が選ばれているとき、「次へ（確認）」で確認（S003）へ移る", async () => {
    const user = setup({ reason: "破損" });
    await user.click(screen.getByTestId("next_button"));
    expect(screen.getByTestId("page")).toHaveTextContent("S003");
  });

  it("s02-v018 act.next 理由が未選択のとき、押しても移らない", async () => {
    const user = setup();
    await user.click(screen.getByTestId("next_button"));
    expect(screen.queryByTestId("page")).not.toBeInTheDocument();
  });
});

describe("S002 状態", () => {
  it("s02-v019 initial 理由が未選択：案内なし、自由記入は入力不可、「次へ」は押せない", () => {
    setup();
    expect(screen.queryByTestId("return_guide")).not.toBeInTheDocument();
    expect(screen.getByTestId("reason_other")).toBeDisabled();
    expect(screen.getByTestId("next_button")).toBeDisabled();
  });

  it("s02-v020 reason_other_selected 理由が「その他」：自由記入が入力可になる", async () => {
    const user = setup();
    await user.click(radio("その他"));
    expect(screen.getByTestId("reason_other")).toBeEnabled();
  });

  it("s02-v021 period_exceeded 期間超過：画面上部にお知らせが出る", async () => {
    setup({ order: ORDER_OVERDUE });
    const notice = await screen.findByTestId("overdue_notice");
    // 「画面の上部」：理由の入力欄より前にある
    expect(notice.compareDocumentPosition(screen.getByTestId("reason")) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });
});
