// 要件：FR-006
// 例の設定値。どれも、要件で決まっていない「仮」の値（要件 §5 の確認が要る点）。実際の運用では、回答で決める

// Q1：返品できる期間の日数。発言が食い違っている（14 日、30 日）。仮に 14 日
export const DEFAULT_RETURN_PERIOD_DAYS = 14;

// Q9：期間の起点。注文日か到着日か未決。仮に「注文日」
export const PERIOD_STARTS_FROM = "orderDate";

// 画面の例を、いつ開いても同じ結果にするための「今日」（JST の日付）。実際の運用では、当日の日付を使う
export const DEMO_TODAY = "2026-12-06";
