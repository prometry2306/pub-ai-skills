// 要件：FR-001、FR-006、NFR-001、NFR-002
// API の窓口。画面と部品は、API を、このファイルの関数だけから呼ぶ（fetch などを、ほかのファイルに書かない）
// 例では、実 API はなく、架空のダミーデータを返す。実 API に替えるときは、この中身だけを替える
// 窓口の関数は、どれも Promise を返す
// 個人情報：氏名は苗字のみ、電話は下四桁のみを返す（NFR-001、NFR-002）。全部は、ダミーにも持たせない
import { DEFAULT_RETURN_PERIOD_DAYS } from "./config.js";

const ORDERS = {
  "A-20261201-0042": {
    orderNo: "A-20261201-0042",
    orderDate: "2026-12-01",
    customer: { surname: "青葉", phoneLast4: "1234" },
    items: [
      { id: "i1", name: "ガラスのマグカップ（青）", model: "MG-0231-B" },
      { id: "i2", name: "木製コースター 4 枚組", model: "CS-1104" },
      { id: "i3", name: "麻のランチョンマット", model: "LM-0870" },
    ],
  },
  "A-20261105-0017": {
    orderNo: "A-20261105-0017",
    orderDate: "2026-11-05",
    customer: { surname: "白石", phoneLast4: "5678" },
    items: [{ id: "i1", name: "磁器のスープボウル", model: "SB-0412" }],
  },
};

const delay = (value) => new Promise((resolve) => setTimeout(() => resolve(value), 150));

// FR-001：注文番号から、注文と商品を呼び出す。登録がなければ null
export function fetchOrder(orderNo) {
  return delay(ORDERS[orderNo] ?? null);
}

// FR-006：返品できる期間の設定を呼び出す（設定の画面は、この例にはない。FR-007 は対象外）
export function fetchSettings() {
  return delay({ returnPeriodDays: DEFAULT_RETURN_PERIOD_DAYS });
}
