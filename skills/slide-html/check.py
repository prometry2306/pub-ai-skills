#!/usr/bin/env python3
"""slide-html の機械チェック。はみ出し、文字数、図の有無を、ヘッドレス Chrome で測る。
使い方: check.py <slide.html>   （指摘が 0 件なら終了コード 0、あれば 1、実行できなければ 2）
Chrome の場所は、環境変数 CHROME で変えられる。"""
import html, json, os, re, subprocess, sys, tempfile

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    src = os.path.abspath(sys.argv[1])
    if not os.path.isfile(src):
        print("ファイルがありません：" + src)
        return 2
    if not os.path.isfile(CHROME):
        print("Chrome が見つかりません：" + CHROME + "（環境変数 CHROME で指定できます）")
        return 2
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "check.js"), encoding="utf-8").read()
    text = open(src, encoding="utf-8").read()
    if "</body>" not in text:
        print("</body> がない html です")
        return 2
    with tempfile.TemporaryDirectory() as d:
        tmp = os.path.join(d, "s.html")
        open(tmp, "w", encoding="utf-8").write(text.replace("</body>", "<script>" + js + "</script></body>"))
        cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--window-size=1280,720",
               "--user-data-dir=" + os.path.join(d, "profile"), "--virtual-time-budget=3000",
               "--dump-dom", "file://" + tmp]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    m = re.search(r'<pre id="slide-check"[^>]*>(\{.*?)</pre>', r.stdout, re.S)
    if not m:
        print("結果を読み取れませんでした（Chrome の出力に結果がありません）")
        return 2
    res = json.loads(html.unescape(m.group(1)))
    total = 0
    mb = os.path.getsize(src) / 1024 / 1024
    if mb > 5:
        print(f"警告：ファイルが {mb:.1f} MB ある（画像は embed_image.py で縮める。目安は 5 MB 以下）")
        total += 1
    for s in res["slides"]:
        mark = "NG" if s["issues"] else "OK"
        print(f'{mark} {s["n"]:>2} 枚目 {s["chars"]:>4} 字  {s["heading"].strip()[:40]}')
        for i in s["issues"]:
            print("      - " + i)
            total += 1
    for w in res["warnings"]:
        print("警告：" + w)
        total += 1
    print(f'スライド {res["count"]} 枚、指摘 {total} 件')
    return 1 if total else 0


sys.exit(main())
