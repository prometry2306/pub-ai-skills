// s02-p001：ビルドした配信物で、S002 の「戻る」「次へ」の押下により、URL が実際に変わる（層 p）
// 出典キー：act.back、act.next（s02-v016、v017 と同じ。層が違う）。ルートは HashRouter（#/ 、#/reason 、#/confirm）
import { expect, test } from "@playwright/test";

test("s02-p001 act.back act.next 「次へ」「戻る」の押下で、URL が実際に変わる", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveURL(/#\/$|\/$/);

  // S001：商品を呼び出して、1 件選び、次へ
  await page.getByTestId("order_no").fill("A-20261201-0042");
  await page.getByTestId("lookup_button").click();
  await page.getByTestId("item_check").first().check();
  await page.getByTestId("next_button").click();
  await expect(page).toHaveURL(/#\/reason$/);

  // S002：理由を選ぶまで「次へ」は押せない。選ぶと確認（S003）へ移る
  await expect(page.getByTestId("next_button")).toBeDisabled();
  await page.getByTestId("reason").getByRole("radio", { name: "破損" }).check();
  await page.getByTestId("next_button").click();
  await expect(page).toHaveURL(/#\/confirm$/);

  // S003：戻ると S002 へ。選んだ理由は残っている
  await page.getByTestId("back_button").click();
  await expect(page).toHaveURL(/#\/reason$/);
  await expect(page.getByTestId("reason").getByRole("radio", { name: "破損" })).toBeChecked();

  // S002：戻ると S001 へ
  await page.getByTestId("back_button").click();
  await expect(page).toHaveURL(/#\/$|\/$/);
});
