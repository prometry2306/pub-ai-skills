#!/usr/bin/env python3
"""画像を、slide html に埋め込める <img>（base64）にして標準出力へ書く。macOS の sips を使う。
使い方:
  embed_image.py <画像> --alt "説明" [--rows 上:下] [--width 幅] [--quality 80]
    --rows   元画像の縦の範囲（ピクセル）。長い画像を、読める大きさの 2 枚に分けるときに使う（0 と下端は、1 ピクセル内側に寄せる）
    --width  出力の幅（既定 1100。スライドの中で読める大きさより大きくしない）
    --quality JPEG の品質（既定 80）
出力: <img class="shot" ...>（コピーして .card.fig の中に貼る）。サイズ（KB）は標準エラーに出す。
画像は、外部ファイルに依存させず、html に埋め込む（1 ファイルで完結させるため）。"""
import argparse, base64, os, shutil, subprocess, sys, tempfile


def sh(*a):
    subprocess.run(a, check=True, capture_output=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--alt", required=True)
    ap.add_argument("--rows", default=None)
    ap.add_argument("--width", type=int, default=1100)
    ap.add_argument("--quality", type=int, default=80)
    a = ap.parse_args()
    if not shutil.which("sips"):
        print("sips がありません（macOS 専用）", file=sys.stderr)
        return 2
    if not os.path.isfile(a.image):
        print("画像がありません：" + a.image, file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as d:
        cur = os.path.join(d, "in")
        shutil.copy(a.image, cur)
        if a.rows:
            y0, y1 = (int(x) for x in a.rows.split(":"))
            w, h = (int(subprocess.run(["sips", "-g", k, cur], capture_output=True, text=True).stdout.split()[-1])
                    for k in ("pixelWidth", "pixelHeight"))
            # sips の癖：オフセット 0 は「指定なし」とみなされ、中央を切る。下端ちょうどまでの切り出しも失敗する
            y0 = max(y0, 1)
            y1 = min(y1, h - 1)
            sh("sips", "--cropOffset", str(y0), "0", "--cropToHeightWidth", str(y1 - y0), str(w), cur)
            got = int(subprocess.run(["sips", "-g", "pixelHeight", cur], capture_output=True, text=True).stdout.split()[-1])
            if got != y1 - y0:
                print(f"切り出しに失敗しました（高さ {got}、期待 {y1 - y0}）", file=sys.stderr)
                return 2
        out = os.path.join(d, "out.jpg")
        sh("sips", "-s", "format", "jpeg", "-s", "formatOptions", str(a.quality), "--resampleWidth", str(a.width), cur, "--out", out)
        data = open(out, "rb").read()
    kb = len(data) / 1024
    print(f"{os.path.basename(a.image)}: {kb:.0f} KB（base64 で約 {kb * 4 / 3:.0f} KB）", file=sys.stderr)
    alt = a.alt.replace('"', "&quot;")
    print(f'<img class="shot" alt="{alt}" src="data:image/jpeg;base64,{base64.b64encode(data).decode()}">')
    return 0


sys.exit(main())
