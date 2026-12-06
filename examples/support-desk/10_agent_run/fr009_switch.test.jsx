import { expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import FontSizeSwitcher from "../05_react/src/components/FontSizeSwitcher.jsx";
it("3 段階を順に選ぶと、段階ごとに --fs が変わる", async () => {
  const user = userEvent.setup(); render(<FontSizeSwitcher />);
  const fs = () => document.documentElement.style.getPropertyValue("--fs");
  expect(fs()).toBe("16px");
  await user.click(screen.getByRole("button", { name: "大" })); expect(fs()).toBe("20px");
  await user.click(screen.getByRole("button", { name: "小" })); expect(fs()).toBe("14px");
  await user.click(screen.getByRole("button", { name: "中" })); expect(fs()).toBe("16px");
});
