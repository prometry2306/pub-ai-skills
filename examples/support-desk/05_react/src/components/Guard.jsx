// 要件：FR-012
// 注文を呼び出す前に、後ろの画面を開いたときは、最初の画面へ戻す
import { Navigate } from "react-router-dom";
import { useSession } from "../session.jsx";

export default function Guard({ children }) {
  const { state } = useSession();
  return state.order ? children : <Navigate to="/" replace />;
}
