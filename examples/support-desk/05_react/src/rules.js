// 要件：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006
// 画面に依存しない、純粋な関数。テストは rules.test.mjs

// FR-003：返品の理由は、この 5 つだけ
export const REASONS = ["サイズ違い", "イメージ違い", "破損", "誤配送", "その他"];

// FR-005：理由ごとの返送方法の案内文。**文面は仮**（要件 Q8：文面と、負担の区分が未決）
export const GUIDES = {
  サイズ違い: "【仮】送料はお客様のご負担です。着払いは使えません。",
  イメージ違い: "【仮】送料はお客様のご負担です。着払いは使えません。",
  破損: "【仮】送料は当店が負担します。着払いか、集荷のどちらかをご案内します。",
  誤配送: "【仮】送料は当店が負担します。着払いか、集荷のどちらかをご案内します。",
  その他: "【仮】送料の負担は、内容を伺ってからご案内します。",
};

export function guideFor(reason) {
  return GUIDES[reason] ?? "";
}

// FR-004：自由記入は、「その他」のときだけ
export function canWriteFreeText(reason) {
  return reason === "その他";
}

// FR-001：注文番号の形（A-日付 8 桁-連番 4 桁）。形の取り決めは、この例の仮
export function isValidOrderNo(text) {
  return /^A-\d{8}-\d{4}$/.test(text.trim());
}

// "YYYY-MM-DD" の 2 つの日付の、日数の差（b - a）。時刻と時差の影響を受けない
export function daysBetween(a, b) {
  const t = (s) => {
    const [y, m, d] = s.split("-").map(Number);
    return Date.UTC(y, m - 1, d);
  };
  return Math.round((t(b) - t(a)) / 86400000);
}

// FR-006：返品できる期間を過ぎているか。起点の日から数えて、日数を超えたら true（ちょうど日数の日は、期間内）
// 日数と起点は、仮（Q1、Q9）。引数で受けるので、決まったら、呼び出す側の値だけを替える
export function isPastReturnPeriod(startDate, today, periodDays) {
  return daysBetween(startDate, today) > periodDays;
}

// FR-002：選んだ商品の id の集合を、1 件、入れ替える（元の配列は変えない）
export function toggleItem(selectedIds, id) {
  return selectedIds.includes(id) ? selectedIds.filter((x) => x !== id) : [...selectedIds, id];
}
