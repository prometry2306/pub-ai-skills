// 要件：FR-013、NFR-001、NFR-002
// 受付の途中の入力を持つ状態（React の Context）。画面を戻っても、入力済みの内容を残す
// 戻ったときに残すか消すかは、Q17 で未決。この例では、仮に「残す」
// 個人情報は、苗字と電話の下四桁だけを、メモリに持つ。localStorage などには、保存しない
import { createContext, useContext, useState } from "react";

const SessionContext = createContext(null);

const EMPTY = { order: null, selectedIds: [], reason: null, freeText: "" };

// initial：試験で、途中の状態から始めるための引数。画面の本番の使い方では渡さない
export function SessionProvider({ children, initial }) {
  const [state, setState] = useState({ ...EMPTY, ...initial });
  const update = (patch) => setState((s) => ({ ...s, ...patch }));
  return <SessionContext.Provider value={{ state, update }}>{children}</SessionContext.Provider>;
}

export function useSession() {
  return useContext(SessionContext);
}
