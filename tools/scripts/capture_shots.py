#!/usr/bin/env python3
"""キー入力で画面をキャプチャする（macOS）。

    p   キャプチャする
    q   終了する

画面設計書のスクリーンショット取りなど、「表示 → 撮る」を手動で繰り返す作業向け。
自動でページを送る機能は持たない。何を撮るかは常に人が決める。

    python3 scripts/capture_shots.py                    Chrome の前面ウィンドウを撮る
    python3 scripts/capture_shots.py -o docs/images     出力先を指定
    python3 scripts/capture_shots.py --prefix s05       ファイル名の接頭辞
    python3 scripts/capture_shots.py --app Safari       別のアプリを対象にする
    python3 scripts/capture_shots.py --screen           画面全体を撮る
    python3 scripts/capture_shots.py --select           撮るたびに範囲をドラッグで選ぶ
    python3 scripts/capture_shots.py --region 0,0,1440,900   固定の座標範囲
    python3 scripts/capture_shots.py --md               撮影一覧の index.md も作る
    python3 scripts/capture_shots.py --hscroll          p で右へスクロールしながら端まで連続撮影

対象アプリを名前で指定するため、**ターミナルを前面にしたまま撮れる**。
ターミナルで p を押すと、裏にある Chrome のウィンドウが撮られる。

必要な権限（初回に macOS が確認を出す）
  ・画面収録   ターミナル（または iTerm 等）に許可する
  ・アクセシビリティ  ウィンドウ位置の取得に使う（--screen / --select では不要）
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime


def die(msg):
    sys.exit(f"エラー: {msg}")


def front_window_bounds(app):
    """指定アプリの前面ウィンドウの位置とサイズを返す。失敗したら None。"""
    script = f'''
    tell application "System Events"
        if not (exists process "{app}") then return "NOPROC"
        tell process "{app}"
            if (count of windows) = 0 then return "NOWIN"
            set p to position of front window
            set s to size of front window
            return (item 1 of p as string) & "," & (item 2 of p as string) & "," & ¬
                   (item 1 of s as string) & "," & (item 2 of s as string)
        end tell
    end tell
    '''
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    out = r.stdout.strip()
    if out == "NOPROC":
        print(f"  ! {app} が起動していません", file=sys.stderr)
        return None
    if out == "NOWIN":
        print(f"  ! {app} にウィンドウがありません", file=sys.stderr)
        return None
    if not re.match(r"^-?\d+,-?\d+,\d+,\d+$", out):
        print(f"  ! ウィンドウ位置を取得できません（アクセシビリティ権限を確認）\n    {r.stderr.strip()}",
              file=sys.stderr)
        return None
    return out


def display_bounds():
    """メインディスプレイの幅と高さ（ポイント）。取れなければ None。"""
    r = subprocess.run(
        ["osascript", "-e",
         'tell application "Finder" to get bounds of window of desktop'],
        capture_output=True, text=True)
    nums = re.findall(r"-?\d+", r.stdout)
    if len(nums) == 4:
        return int(nums[2]), int(nums[3])
    return None


def clamp_rect(rect):
    """画面外にはみ出した矩形を画面内に収める。

    screencapture -R は、負の座標や画面外を含む矩形を
    "could not create image from rect" で拒否する。
    サブディスプレイ、画面外に寄ったウィンドウ、最小化したウィンドウで起きる。
    """
    x, y, w, h = (int(v) for v in rect.split(","))
    if w <= 0 or h <= 0:
        return None, f"ウィンドウの大きさが 0 です（{rect}）。最小化されていませんか"
    d = display_bounds()
    if d:
        dw, dh = d
        x2, y2 = min(x + w, dw), min(y + h, dh)
        x, y = max(x, 0), max(y, 0)
        w, h = x2 - x, y2 - y
        if w <= 0 or h <= 0:
            return None, (f"ウィンドウが画面外にあります（{rect} / 画面 {dw}x{dh}）。"
                          "メインディスプレイへ移動してください")
    return f"{x},{y},{w},{h}", None


def capture(dst, args):
    """1枚撮る。成功したら True。"""
    cmd = ["screencapture", "-x"]          # -x = シャッター音を鳴らさない
    if args.select:
        cmd.append("-s")                   # ドラッグで範囲選択
    elif args.screen:
        pass                               # 画面全体
    elif args.region:
        cmd += ["-R", args.region]
    else:
        raw = front_window_bounds(args.app)
        if raw is None:
            return False
        b, err = clamp_rect(raw)
        if b is None:
            print(f"  ! {err}", file=sys.stderr)
            return False
        if b != raw:
            print(f"  * 矩形を画面内に補正しました: {raw} → {b}", file=sys.stderr)
        cmd += ["-R", b]
    if args.delay:
        cmd += ["-T", str(args.delay)]
    cmd.append(dst)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode == 0 and os.path.exists(dst):
        return True

    err = r.stderr.strip() or "screencapture が異常終了"
    rect = cmd[cmd.index("-R") + 1] if "-R" in cmd else "(範囲指定なし)"
    print(f"  ! 撮影に失敗しました: {err}   矩形={rect}", file=sys.stderr)

    # 矩形が拒否された場合は画面全体で撮り直す（撮り逃しを防ぐ）
    if "-R" in cmd and not args.no_fallback:
        alt = [c for c in cmd if c not in ("-R", rect)]
        r2 = subprocess.run(alt, capture_output=True, text=True)
        if r2.returncode == 0 and os.path.exists(dst):
            print("  * 画面全体で撮り直しました（--screen 相当）", file=sys.stderr)
            return True
    return False


def selftest(outdir, args):
    """権限と撮影経路だけを確認する（キー入力を経由しない）。"""
    print("--- 動作確認 ---")
    print(f"  対象アプリ  : {args.app}")
    if not (args.screen or args.select or args.region):
        b = front_window_bounds(args.app)
        print(f"  ウィンドウ位置: {b if b else '取得できません'}")
        print(f"  画面サイズ  : {display_bounds() or '取得できません'}")
        if b:
            cl, err = clamp_rect(b)
            print(f"  補正後の矩形: {cl if cl else err}")
        if b is None:
            print("  → アクセシビリティ権限、またはアプリの起動状態を確認してください")
            return False
    dst = os.path.join(outdir, "_selftest.png")
    ok = capture(dst, args)
    if not ok:
        print("  → 撮影に失敗しました")
        return False
    size = os.path.getsize(dst) / 1024
    print(f"  撮影        : OK  {dst}  {size:.0f}KB")
    if size < 5:
        print("  ! 画像が極端に小さいです。画面収録の権限が無いと真っ黒な画像になります")
    return True


def scroll_right(app, step):
    """対象ウィンドウ中央にマウスを移し、step px だけ右へスクロールする。

    JXA から CGEvent を送る（追加ライブラリ不要）。ホイールのイベントは
    マウス位置のウィンドウに届くため、先にカーソルを移す。
    横軸は負の値で「右へ」進む。
    """
    b = front_window_bounds(app)
    if b is None:
        return False
    x, y, w, h = (int(v) for v in b.split(","))
    cx, cy = x + w // 2, y + h // 2
    js = f"""
    ObjC.import('CoreGraphics');
    var mv = $.CGEventCreateMouseEvent($(), $.kCGEventMouseMoved, {{x:{cx}, y:{cy}}}, 0);
    $.CGEventPost($.kCGHIDEventTap, mv);
    delay(0.1);
    var ev = $.CGEventCreateScrollWheelEvent2($(), 0, 2, 0, {-int(step)}, 0);
    $.CGEventPost($.kCGHIDEventTap, ev);
    """
    r = subprocess.run(["osascript", "-l", "JavaScript", "-e", js],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  ! スクロールに失敗しました: {r.stderr.strip()}", file=sys.stderr)
        return False
    return True


def turn_page(app, direction):
    """対象アプリを前面にして矢印キーを送る（Kindle 等のページ送り用）。

    direction: right=→キー / left=←キー。
    縦書き（右開き）の本は left、横書き（左開き）の本は right で進む。
    """
    code = 124 if direction == "right" else 123
    script = f'''
    tell application "{app}" to activate
    delay 0.3
    tell application "System Events" to key code {code}
    '''
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  ! キー送信に失敗しました: {r.stderr.strip()}", file=sys.stderr)
        return False
    return True


def file_digest(path):
    import hashlib
    with open(path, "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()


def capture_hscroll(args, n, ext, shots):
    """右へスクロールしながら撮る。直前と同じ画像になったら端と判断して止める。

    戻り値は次の採番。端判定のための最後の重複画像は削除する。
    """
    step = args.scroll_step
    if not step and not args.turn:
        raw = front_window_bounds(args.app)
        step = int(int(raw.split(",")[2]) * 0.9) if raw else 800   # 1割は重ねる
    prev = None
    for i in range(args.scroll_max):
        name = f"{args.prefix}_{n:03d}.{ext}"
        dst = os.path.join(args.outdir, name)
        if not capture(dst, args):
            break
        d = file_digest(dst)
        if d == prev:
            os.remove(dst)
            print("  * 最後に到達しました" if args.turn else "  * 右端に到達しました")
            break
        prev = d
        ts = datetime.now().strftime("%H:%M:%S")
        print(f"  [{len(shots) + 1:3d}] {name}  {os.path.getsize(dst) / 1024:.0f}KB  {ts}")
        shots.append((name, ts))
        n += 1
        ok = turn_page(args.app, args.turn) if args.turn else scroll_right(args.app, step)
        if not ok:
            break
        time.sleep(args.scroll_wait)
    else:
        print(f"  * 上限 {args.scroll_max} 枚に達しました（--scroll-max で変更）")
    return n


def next_index(outdir, prefix, ext):
    """既存ファイルの続きから採番する（追い撮りできるように）。"""
    pat = re.compile(rf"^{re.escape(prefix)}_(\d+)\.{ext}$")
    used = [int(m.group(1)) for f in os.listdir(outdir) if (m := pat.match(f))]
    return max(used) + 1 if used else 1


def ask_dialog(shot_count, target):
    """ダイアログで確認する。撮る=True / やめる=False。

    ターミナルのキー入力を使わないため、どのアプリを操作していても確実に効く。
    """
    msg = (f"撮影しますか\n\n対象: {target}\n撮影済み: {shot_count} 枚"
           .replace('"', "'"))
    script = f'''
    tell application "System Events"
        activate
        set r to display dialog "{msg}" buttons {{"中止", "撮影"}} ¬
            default button "撮影" with title "capture"
        return button returned of r
    end tell
    '''
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return r.stdout.strip() == "撮影"


def read_key_enter():
    """Enter を押して確定する方式（生キー入力がうまく効かない環境向け）。"""
    try:
        line = input()
    except EOFError:
        return "q"
    return (line.strip() or "p")[0]


def read_key():
    """Enter を待たずに1文字読む。"""
    import termios
    import tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        b = os.read(fd, 1)          # sys.stdin.read だとバッファで待たされることがある
        return b.decode("utf-8", "replace") if b else "q"
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def write_index(outdir, shots):
    path = os.path.join(outdir, "index.md")
    lines = [
        "# キャプチャ一覧", "",
        f"- 撮影日: {datetime.now().strftime('%Y-%m-%d')}",
        f"- 枚数: {len(shots)}", "", "---", "",
    ]
    for name, ts in shots:
        lines += [f"**{name}**（{ts}）", "", f"![{name}]({name})", ""]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return path


def main():
    ap = argparse.ArgumentParser(
        description="キー入力で画面をキャプチャする（p=撮る / q=終了）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__.split("必要な権限")[0].split("\n", 2)[2])
    ap.add_argument("-o", "--outdir", default="./captures", help="出力先（既定: ./captures）")
    ap.add_argument("--prefix", default="shot", help="ファイル名の接頭辞（既定: shot）")
    ap.add_argument("--app", default="Google Chrome", help="対象アプリ名（既定: Google Chrome）")
    ap.add_argument("--screen", action="store_true", help="画面全体を撮る")
    ap.add_argument("--select", action="store_true", help="撮るたびに範囲をドラッグで選ぶ")
    ap.add_argument("--region", help="固定の範囲 x,y,w,h")
    ap.add_argument("--format", default="png", choices=["png", "jpg", "pdf", "tiff"],
                    help="保存形式（既定: png）")
    ap.add_argument("--delay", type=int, default=0, help="撮影までの待ち秒数")
    ap.add_argument("--md", action="store_true", help="撮影一覧の index.md も作る")
    ap.add_argument("--hscroll", action="store_true",
                    help="p を押すと右へスクロールしながら端まで連続撮影する")
    ap.add_argument("--turn", choices=["right", "left"],
                    help="--hscroll のとき、スクロールの代わりに矢印キーでページを送る"
                         "（Kindle 用。横書き=right / 縦書き=left）")
    ap.add_argument("--scroll-step", type=int, default=0,
                    help="1回のスクロール量 px（既定: ウィンドウ幅の9割）")
    ap.add_argument("--scroll-wait", type=float, default=0.8,
                    help="スクロール後の待ち秒数（既定: 0.8）")
    ap.add_argument("--scroll-max", type=int, default=30,
                    help="連続撮影の上限枚数（既定: 30）")
    ap.add_argument("--keytest", action="store_true",
                    help="キー入力だけを確認する（撮影しない）")
    ap.add_argument("--test", action="store_true",
                    help="権限と撮影経路だけを確認して終了する（キー入力を使わない）")
    ap.add_argument("--no-fallback", action="store_true",
                    help="矩形指定が失敗しても画面全体で撮り直さない")
    ap.add_argument("--dialog", action="store_true",
                    help="キー入力ではなくダイアログ（撮影／中止）で操作する")
    ap.add_argument("--enter", action="store_true",
                    help="1キーではなく Enter 確定で操作する（生キー入力が効かない場合）")
    args = ap.parse_args()

    if sys.platform != "darwin":
        die("macOS 専用です（screencapture コマンドを使います）")
    if not shutil.which("screencapture"):
        die("screencapture が見つかりません")
    if args.turn:
        args.hscroll = True
    if args.hscroll and (args.select or args.screen or args.region):
        die("--hscroll はウィンドウ撮影専用です（--select / --screen / --region とは併用できません）")
    if args.region and not re.match(r"^-?\d+,-?\d+,\d+,\d+$", args.region):
        die("--region は x,y,w,h の形式で指定してください")

    os.makedirs(args.outdir, exist_ok=True)

    if args.keytest:
        print("キー入力の確認。何かキーを押してください（q で終了）")
        print(f"  端末か: {sys.stdin.isatty()}   TERM={os.environ.get('TERM', '(未設定)')}")
        if not sys.stdin.isatty():
            die("標準入力が端末ではありません。ターミナルから直接実行してください")
        while True:
            k = read_key()
            print(f"  受信: {k!r}")
            if k in ("q", "\x03", "\x04"):
                break
        print("終了しました")
        sys.exit(0)

    if args.test:
        sys.exit(0 if selftest(args.outdir, args) else 1)

    if not args.dialog and not sys.stdin.isatty():
        die("標準入力が端末ではありません。--dialog を使うか、ターミナルから直接実行してください")

    ext = args.format
    n = next_index(args.outdir, args.prefix, ext)

    target = ("画面全体" if args.screen else
              "ドラッグで選択" if args.select else
              f"範囲 {args.region}" if args.region else
              f"{args.app} の前面ウィンドウ")
    print(f"対象   : {target}")
    print(f"出力先 : {os.path.abspath(args.outdir)}")
    if args.dialog:
        print("操作   : ダイアログの「撮影」で1枚撮る／「中止」で終了")
    else:
        print("操作   : p = キャプチャ / q = 終了"
              + ("（入力後に Enter）" if args.enter else "（Enter 不要）"))
        print("         ※ キーは**このターミナルが前面のとき**だけ届きます。")
        print("           ブラウザのスクロールは、マウスカーソルを重ねるだけで操作できます。")
    if n > 1:
        print(f"         既存 {n - 1} 枚の続きから採番します")
    print()

    shots = []
    try:
        while True:
            if args.dialog:
                if not ask_dialog(len(shots), target):
                    break
                time.sleep(0.4)          # ダイアログが消えてから撮る
                key = "p"
            else:
                key = read_key_enter() if args.enter else read_key()
            if key in ("q", "\x03", "\x04"):        # q / Ctrl-C / Ctrl-D
                break
            if key != "p":
                shown = repr(key)[1:-1] or "?"
                print(f"  [?] '{shown}' には何も割り当てていません（p=撮影 / q=終了）")
                continue
            if args.hscroll:
                n = capture_hscroll(args, n, ext, shots)
                continue
            name = f"{args.prefix}_{n:03d}.{ext}"
            dst = os.path.join(args.outdir, name)
            if capture(dst, args):
                ts = datetime.now().strftime("%H:%M:%S")
                size = os.path.getsize(dst) / 1024
                print(f"  [{len(shots) + 1:3d}] {name}  {size:.0f}KB  {ts}")
                shots.append((name, ts))
                n += 1
    except KeyboardInterrupt:
        pass

    print(f"\n{len(shots)} 枚を保存しました → {os.path.abspath(args.outdir)}")
    if args.md and shots:
        print(f"一覧: {write_index(args.outdir, shots)}")


if __name__ == "__main__":
    main()
