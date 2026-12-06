// 要件：FR-012
// ルートの定義。HashRouter を使う（どの置き場所でも、サーバーの設定なしで動く）
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { HashRouter, Route, Routes } from "react-router-dom";
import { SessionProvider } from "./session.jsx";
import Guard from "./components/Guard.jsx";
import Order from "./screens/Order.jsx";
import Reason from "./screens/Reason.jsx";
import Confirm from "./screens/Confirm.jsx";
import "./styles.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <SessionProvider>
      <HashRouter>
        <header><strong>あおば雑貨店 返品・交換の受付（架空の例）</strong></header>
        <main>
          <Routes>
            <Route path="/" element={<Order />} />
            <Route path="/reason" element={<Guard><Reason /></Guard>} />
            <Route path="/confirm" element={<Guard><Confirm /></Guard>} />
          </Routes>
        </main>
      </HashRouter>
    </SessionProvider>
  </StrictMode>,
);
