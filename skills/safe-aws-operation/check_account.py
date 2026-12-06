#!/usr/bin/env python3
"""使っている AWS アカウントが、許可したものか確かめる（読み取りのみ）。
使い方: check_account.py [--profile 名前] [--expect 12桁のID]
  --expect を省くと、環境変数 AWS_ALLOWED_ACCOUNT を使う。
出力: アカウント ID の下 4 桁と、一致したかどうか。認証情報は出さない。
終了コード: 0 一致 / 1 不一致、または確認できない / 2 使い方の誤り"""
import os, re, shutil, subprocess, sys

def main(argv):
    profile = expect = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print(__doc__); return 2
        if a == "--profile" and i + 1 < len(argv):
            profile = argv[i + 1]; i += 2
        elif a == "--expect" and i + 1 < len(argv):
            expect = argv[i + 1]; i += 2
        else:
            print(__doc__); return 2
    expect = expect or os.environ.get("AWS_ALLOWED_ACCOUNT", "")
    if not re.fullmatch(r"\d{12}", expect):
        print("許可するアカウント（12 桁）が、--expect か AWS_ALLOWED_ACCOUNT で指定されていない"); return 2
    if not shutil.which("aws"):
        print("aws コマンドが見つからない"); return 1
    cmd = ["aws", "sts", "get-caller-identity", "--query", "Account", "--output", "text"]
    if profile:
        cmd += ["--profile", profile]
    r = subprocess.run(cmd, capture_output=True, text=True)
    acct = r.stdout.strip()
    if r.returncode != 0 or not re.fullmatch(r"\d{12}", acct):
        print("アカウントを確認できない（認証の失敗、または出力の想定外）。操作しない"); return 1
    if acct == expect:
        print(f"一致：許可したアカウント（…{acct[-4:]}）"); return 0
    print(f"不一致：使っているアカウント（…{acct[-4:]}）は、許可したもの（…{expect[-4:]}）と違う。操作しない"); return 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
