// slide-html の機械チェック。check.py が、対象の html の末尾に差し込んで実行する。
// 結果は、id が slide-check の pre 要素に、JSON で書き出す。
(() => {
  const LIM = 220, LIM_TABLE = 400, FOOT = 56;
  const slides = [...document.querySelectorAll(".slide")];
  const out = { count: slides.length, slides: [], warnings: [] };
  let textOnlyRun = 0;
  slides.forEach((s, k) => {
    slides.forEach((x) => x.classList.remove("on"));
    s.classList.add("on");
    const issues = [];
    const sr = s.getBoundingClientRect();
    const scale = sr.width / s.offsetWidth || 1;
    if (s.scrollHeight > s.clientHeight + 1 || s.scrollWidth > s.clientWidth + 1) issues.push("スライドの外にはみ出している");
    const limit = sr.bottom - FOOT * scale;
    let hit = null;
    s.querySelectorAll(".body *").forEach((e) => {
      const r = e.getBoundingClientRect();
      if (r.width && r.height && r.bottom > limit + 1 && !hit) hit = e;
    });
    if (hit) issues.push("下の余白（フッタ領域）に食い込んでいる：<" + hit.tagName.toLowerCase() + "> " + (hit.textContent || "").trim().slice(0, 20));
    s.querySelectorAll("svg").forEach((v) => {
      const vr = v.getBoundingClientRect();
      let bad = null;
      v.querySelectorAll("text").forEach((t) => {
        const r = t.getBoundingClientRect();
        if (r.width && (r.right > vr.right + 1 || r.left < vr.left - 1) && !bad) bad = t;
      });
      if (bad) issues.push("図の中の文字が、図の枠の外に出ている：" + bad.textContent.trim().slice(0, 20));
      // 文字が、それを囲む箱（rect）の右端を超えていないか
      const rects = [...v.querySelectorAll("rect")].map((e) => e.getBoundingClientRect());
      let over = null;
      v.querySelectorAll("text").forEach((t) => {
        if (over) return;
        const tr = t.getBoundingClientRect();
        if (!tr.width) return;
        let box = null;
        rects.forEach((r) => {
          if (r.left <= tr.left + 1 && r.top <= tr.top + 1 && r.bottom >= tr.bottom - 1 && tr.left < r.right &&
              (!box || r.width * r.height < box.width * box.height)) box = r;
        });
        if (box && tr.right > box.right + 1) over = t;
      });
      if (over) issues.push("図の中の文字が、囲む箱の右端を超えている：" + over.textContent.trim().slice(0, 20));
    });
    const c = s.cloneNode(true);
    c.querySelectorAll(".foot,script,style").forEach((n) => n.remove());
    const chars = c.textContent.replace(/\s+/g, "").length;
    const hasTable = !!s.querySelector("table");
    const lim = hasTable ? LIM_TABLE : LIM;
    if (chars > lim) issues.push("文字数 " + chars + " が上限 " + lim + " を超えている");
    // 画像が読み込めているか（base64 の欠けや壊れ）
    s.querySelectorAll("img").forEach((im) => {
      if (!im.complete || !im.naturalWidth) issues.push("画像を読み込めていない：" + (im.alt || "（alt なし）").slice(0, 20));
      else if (!im.alt) issues.push("画像に alt（説明）がない");
    });
    // 番号の 0 埋め（01、02）。番号だけの要素と、見出しの先頭を見る
    let zero = null;
    s.querySelectorAll("h1,h2,h3,span,b,div,td").forEach((e) => {
      if (zero || e.children.length) return;
      const t = (e.textContent || "").trim();
      if (/^0\d$/.test(t) || (/^H[1-3]$/.test(e.tagName) && /^0\d[\s.、:：]/.test(t))) zero = t;
    });
    if (zero) issues.push("番号が 0 で埋められている：" + zero);
    const isTitle = s.classList.contains("title");
    const hasFig = !!s.querySelector("svg,img,table,canvas");
    if (!isTitle && !hasFig) { textOnlyRun++; issues.push("図・表・画像がない"); } else { textOnlyRun = 0; }
    if (textOnlyRun === 3) out.warnings.push("文字だけのスライドが 3 枚続いている（" + (k - 1) + "〜" + (k + 1) + " 枚目）");
    out.slides.push({ n: k + 1, heading: (s.querySelector("h1,h2") || {}).textContent || "", chars, issues });
  });
  const pre = document.createElement("pre");
  pre.id = "slide-check";
  pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
})();
