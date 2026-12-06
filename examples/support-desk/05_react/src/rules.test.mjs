import { test } from "node:test";
import assert from "node:assert/strict";
import {
  REASONS, guideFor, canWriteFreeText, isValidOrderNo, daysBetween, isPastReturnPeriod, toggleItem,
} from "./rules.js";

test("FR-003：理由は 5 つで、それぞれに案内文がある", () => {
  assert.equal(REASONS.length, 5);
  for (const r of REASONS) assert.ok(guideFor(r).length > 0, r);
  assert.equal(guideFor("存在しない理由"), "");
});

test("FR-004：自由記入は、「その他」のときだけ", () => {
  assert.equal(canWriteFreeText("その他"), true);
  for (const r of REASONS.filter((x) => x !== "その他")) assert.equal(canWriteFreeText(r), false, r);
  assert.equal(canWriteFreeText(null), false);
});

test("注文番号の形", () => {
  assert.equal(isValidOrderNo("A-20261201-0042"), true);
  assert.equal(isValidOrderNo(" A-20261201-0042 "), true);
  assert.equal(isValidOrderNo("20261201-0042"), false);
  assert.equal(isValidOrderNo(""), false);
});

test("日数の差（月またぎ、うるう年）", () => {
  assert.equal(daysBetween("2026-12-01", "2026-12-06"), 5);
  assert.equal(daysBetween("2026-11-30", "2026-12-01"), 1);
  assert.equal(daysBetween("2028-02-28", "2028-03-01"), 2);
  assert.equal(daysBetween("2026-12-06", "2026-12-01"), -5);
});

test("FR-006：期間の境目（14 日ちょうどは期間内、15 日目は超過）", () => {
  assert.equal(isPastReturnPeriod("2026-11-22", "2026-12-06", 14), false);
  assert.equal(isPastReturnPeriod("2026-11-21", "2026-12-06", 14), true);
  assert.equal(isPastReturnPeriod("2026-12-06", "2026-12-06", 14), false);
});

test("FR-006：日数を変えると、判定が変わる（Q1 が決まったときの確認）", () => {
  assert.equal(isPastReturnPeriod("2026-11-05", "2026-12-06", 14), true);
  assert.equal(isPastReturnPeriod("2026-11-05", "2026-12-06", 30), true);
  assert.equal(isPastReturnPeriod("2026-11-10", "2026-12-06", 30), false);
});

test("FR-002：商品の選択の入れ替え。元の配列は変えない", () => {
  const a = ["i1"];
  const b = toggleItem(a, "i2");
  assert.deepEqual(b, ["i1", "i2"]);
  assert.deepEqual(a, ["i1"]);
  assert.deepEqual(toggleItem(b, "i1"), ["i2"]);
});
