// 画面設計書 08_screen_spec/s01.yml（S001 注文番号と商品の選択）から起こした単体試験（v）
// 試験項目の一覧と出典キーは、README.md の「S001 の試験項目マッピング表」。試験名の先頭の ID が、その行
// 期待値は、設計書の値をそのまま使う。実装の窓口（api.js）は、架空のダミーに差し替える
import { describe, expect, it, vi } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import Order from "../05_react/src/screens/Order.jsx";
import { SessionProvider, useSession } from "../05_react/src/session.jsx";

const ORDER = {
  orderNo: "A-20261201-0042",
  orderDate: "2026-12-01",
  customer: { surname: "青葉", phoneLast4: "1234" },
  items: [
    { id: "i1", name: "ガラスのマグカップ（青）", model: "MG-0231-B" },
    { id: "i2", name: "木製コースター 4 枚組", model: "CS-1104" },
    { id: "i3", name: "麻のランチョンマット", model: "LM-0870" },
  ],
};
const OTHER = { ...ORDER, orderNo: "A-20261105-0017", items: [{ id: "i1", name: "磁器のスープボウル", model: "SB-0412" }] };
vi.mock("../05_react/src/api.js", () => ({
  fetchOrder: (no) => Promise.resolve({ "A-20261201-0042": ORDER, "A-20261105-0017": OTHER }[no] ?? null),
}));

// 「次へ」で S002 に移ったときに、保持された選択を読むための、試験用の画面
function NextProbe() {
  const { state } = useSession();
  return <p data-testid="page">S002 選択={state.selectedIds.join(",")}</p>;
}

function setup() {
  const user = userEvent.setup();
  render(
    <SessionProvider>
      <MemoryRouter initialEntries={["/"]}>
        <Routes>
          <Route path="/" element={<Order />} />
          <Route path="/reason" element={<NextProbe />} />
        </Routes>
      </MemoryRouter>
    </SessionProvider>,
  );
  return user;
}
const lookup = async (user, no = "A-20261201-0042") => {
  await user.type(screen.getByTestId("order_no"), no);
  await user.click(screen.getByTestId("lookup_button"));
};
const checks = () => screen.queryAllByTestId("item_check");

describe("S001 表示", () => {
  it("s01-v001 S001-FN-01-01 進行表示は、5 つの段階を、この順に出す", () => {
    setup();
    const labels = within(screen.getByTestId("steps")).getAllByRole("listitem").map((li) => li.textContent);
    expect(labels).toEqual(["1 注文番号", "2 商品", "3 理由", "4 返送方法", "5 確認"]);
  });

  it("s01-v002 S001-FN-01-01 強調するのは、現在の段階（1 注文番号、2 商品）だけ", () => {
    setup();
    const current = within(screen.getByTestId("steps")).getAllByRole("listitem").filter((li) => li.getAttribute("aria-current") === "step");
    expect(current.map((li) => li.textContent)).toEqual(["1 注文番号", "2 商品"]);
  });

  it("s01-v003 S001-FN-02-01 注文番号の入力欄は、空で始まるテキスト入力", () => {
    setup();
    const input = screen.getByTestId("order_no");
    expect(input).toHaveAttribute("type", "text");
    expect(input).toHaveValue("");
  });

  it("s01-v004 S001-FN-02-02 「商品を呼び出す」ボタンの文言", () => {
    setup();
    expect(screen.getByTestId("lookup_button")).toHaveTextContent("商品を呼び出す");
  });

  it("s01-v005 S001-FN-03-01 商品一覧は、商品ごとに 1 行で、商品名と型番を出す", async () => {
    const user = setup();
    await lookup(user);
    const rows = within(screen.getByTestId("item_list")).getAllByRole("row").slice(1); // 見出しの行を除く
    expect(rows.map((r) => [...r.querySelectorAll("td")].slice(1).map((td) => td.textContent))).toEqual([
      ["ガラスのマグカップ（青）", "MG-0231-B"],
      ["木製コースター 4 枚組", "CS-1104"],
      ["麻のランチョンマット", "LM-0870"],
    ]);
  });

  it("s01-v006 S001-FN-03-02 返品の対象にするチェックは、商品ごとに 1 つで、初期は未選択", async () => {
    const user = setup();
    await lookup(user);
    expect(checks()).toHaveLength(3);
    for (const c of checks()) expect(c).not.toBeChecked();
  });

  it("s01-v007 S001-FN-03-02 複数の商品を選べる", async () => {
    const user = setup();
    await lookup(user);
    await user.click(checks()[0]);
    await user.click(checks()[2]);
    expect(checks().map((c) => c.checked)).toEqual([true, false, true]);
  });

  it("s01-v008 S001-FN-04-01 「次へ（理由）」の文言", () => {
    setup();
    expect(screen.getByTestId("next_button")).toHaveTextContent("次へ（理由）");
  });

  it("s01-v009 S001-FN-04-01 商品を呼び出す前は、「次へ」は押せない", () => {
    setup();
    expect(screen.getByTestId("next_button")).toBeDisabled();
  });

  it("s01-v010 S001-FN-04-01 商品を呼び出しても、1 件も選ばないうちは、「次へ」は押せない", async () => {
    const user = setup();
    await lookup(user);
    expect(screen.getByTestId("next_button")).toBeDisabled();
  });

  it("s01-v011 S001-FN-04-01 1 件選ぶと、「次へ」が押せる", async () => {
    const user = setup();
    await lookup(user);
    await user.click(checks()[1]);
    expect(screen.getByTestId("next_button")).toBeEnabled();
  });
});

describe("S001 操作", () => {
  it("s01-v012 act.lookup 形が正しく、注文管理システムにあるとき、商品一覧を出し、選択を空にする", async () => {
    const user = setup();
    await lookup(user);
    await user.click(checks()[0]);
    await user.clear(screen.getByTestId("order_no"));
    await user.type(screen.getByTestId("order_no"), "A-20261105-0017");
    await user.click(screen.getByTestId("lookup_button"));
    expect(await screen.findByText("磁器のスープボウル")).toBeInTheDocument();
    expect(checks()).toHaveLength(1);
    expect(checks()[0]).not.toBeChecked();
    expect(screen.queryByTestId("message")).not.toBeInTheDocument();
  });

  // 形が正しくない例：桁数の不足、小文字、区切りなし、空。呼び出しは行われず、MSG-001 が出る
  it.each(["A-2026120-0042", "a-20261201-0042", "A20261201-0042", "A-20261201-004", ""])("s01-v013 act.lookup MSG-001 形が正しくない注文番号「%s」で、エラーを出す", async (no) => {
    const user = setup();
    if (no) await user.type(screen.getByTestId("order_no"), no);
    await user.click(screen.getByTestId("lookup_button"));
    expect(screen.getByTestId("message")).toHaveTextContent("注文番号の形が正しくありません（例：A-20261201-0042）。");
    expect(screen.queryByTestId("item_list")).not.toBeInTheDocument();
  });

  it("s01-v014 MSG-001 エラーの位置は、ボタンの下", async () => {
    const user = setup();
    await user.click(screen.getByTestId("lookup_button"));
    const button = screen.getByTestId("lookup_button");
    expect(button.compareDocumentPosition(screen.getByTestId("message")) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  it("s01-v015 act.lookup MSG-002 形は正しいが、注文管理システムにないとき、エラーを出し、商品一覧を消す", async () => {
    const user = setup();
    await lookup(user); // 先に、商品を呼び出しておく
    await user.clear(screen.getByTestId("order_no"));
    await user.type(screen.getByTestId("order_no"), "A-20990101-9999");
    await user.click(screen.getByTestId("lookup_button"));
    expect(await screen.findByText("その注文番号は、注文管理システムにありません。")).toBeInTheDocument();
    expect(screen.queryByTestId("item_list")).not.toBeInTheDocument();
    expect(screen.getByTestId("next_button")).toBeDisabled();
  });

  it("s01-v016 MSG-002 エラーの位置は、ボタンの下", async () => {
    const user = setup();
    await lookup(user, "A-20990101-9999");
    const message = await screen.findByTestId("message");
    expect(screen.getByTestId("lookup_button").compareDocumentPosition(message) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  it("s01-v017 act.next 選んだ商品を保持して、次の段階（S002）へ移る", async () => {
    const user = setup();
    await lookup(user);
    await user.click(checks()[0]);
    await user.click(checks()[2]);
    await user.click(screen.getByTestId("next_button"));
    expect(screen.getByTestId("page")).toHaveTextContent("S002 選択=i1,i3");
  });

  it("s01-v018 act.next 1 件も選んでいないとき、押しても移らない", async () => {
    const user = setup();
    await lookup(user);
    await user.click(screen.getByTestId("next_button"));
    expect(screen.queryByTestId("page")).not.toBeInTheDocument();
  });
});

describe("S001 状態", () => {
  it("s01-v019 initial 注文番号が空：商品一覧は出ない。「次へ」は押せない", () => {
    setup();
    expect(screen.getByTestId("order_no")).toHaveValue("");
    expect(screen.queryByTestId("item_list")).not.toBeInTheDocument();
    expect(screen.queryAllByTestId("item_check")).toHaveLength(0);
    expect(screen.getByTestId("next_button")).toBeDisabled();
  });

  it("s01-v020 order_loaded 商品が呼び出された：一覧が出る。1 件も選ばないうちは「次へ」は押せない", async () => {
    const user = setup();
    await lookup(user);
    expect(screen.getByTestId("item_list")).toBeInTheDocument();
    expect(screen.getByTestId("next_button")).toBeDisabled();
  });
});
