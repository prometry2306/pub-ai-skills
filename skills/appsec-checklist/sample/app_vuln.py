"""試験用の、わざと危険に書いたサンプル（実在のアプリではない）。"""
import hashlib
import pickle
import subprocess

import requests
import yaml
from flask import Flask, request

app = Flask(__name__)
app.config["DEBUG"] = True
DB_PASSWORD = "dummy-password-for-test"          # 試験用の架空の値


@app.route("/orders/<order_id>")
def get_order(order_id):
    # 所有者を確認せず、ID だけで取得する
    cur = db.execute(f"SELECT * FROM orders WHERE id = {order_id}")
    return cur.fetchone()


@app.route("/fetch")
def fetch():
    url = request.args.get("url")
    return requests.get(request.args.get("url")).text


@app.route("/run")
def run():
    subprocess.run("ls " + request.args.get("dir"), shell=True)
    return "ok"


def load_session(blob):
    return pickle.loads(blob)


def load_config(text):
    return yaml.load(text)


def hash_password(pw):
    return hashlib.md5(pw.encode()).hexdigest()


def ask_llm_and_run(llm, prompt):
    answer = llm.complete(prompt)
    exec(answer)               # モデルの出力を、そのまま実行する


def safe_call():
    try:
        risky()
    except Exception: pass


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
