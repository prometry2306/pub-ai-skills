# Dockerfile 作成お作法

マルチステージビルドを基本とし、セキュリティ・可観測性・デバッグ効率を両立するための規約。  
対象: `api.Dockerfile` / `worker.Dockerfile` / `schedulers.Dockerfile` / `web.Dockerfile`

---

## 1. ロケール設定

### 推奨: `LANG=C.UTF-8`（追加パッケージ不要）

`python:3.13-slim-bookworm` は `locales` パッケージを含まないため、  
**追加インストールなしで UTF-8 を有効にできる `C.UTF-8`** を使用する。

```dockerfile
ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8
```

### 日本語ロケールが必要な場合

ファイル名・メッセージで日本語をフルサポートしたい場合は `locales` をインストールする。  
ただしイメージサイズが増加するため、実際に必要かを確認してから追加する。

```dockerfile
RUN apt-get update \
    && apt-get install -y --no-install-recommends locales \
    && locale-gen ja_JP.UTF-8 \
    && rm -rf /var/lib/apt/lists/*

ENV LANG=ja_JP.UTF-8 \
    LC_ALL=ja_JP.UTF-8
```

### Alpine ベース（nginx:alpine）

Alpine は `musl libc` のため locale 設定は限定的。`LANG` 環境変数のみ設定で対応する。

```dockerfile
ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8
```

---

## 2. タイムゾーン設定

### Debian ベース（python:3.13-slim-bookworm）

`tzdata` パッケージをインストールし `/etc/localtime` にシンボリックリンクを張る。  
`TZ` 環境変数も併せて設定することで、Python の `datetime.now()` や  
ログの `asctime` が JST で出力される。

```dockerfile
RUN apt-get update \
    && apt-get install -y --no-install-recommends tzdata \
    && ln -sf /usr/share/zoneinfo/Asia/Tokyo /etc/localtime \
    && echo "Asia/Tokyo" > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

ENV TZ=Asia/Tokyo
```

### Alpine ベース（nginx:alpine）

```dockerfile
RUN apk add --no-cache tzdata \
    && cp /usr/share/zoneinfo/Asia/Tokyo /etc/localtime \
    && echo "Asia/Tokyo" > /etc/timezone \
    && rm -rf /usr/share/zoneinfo /var/cache/apk/*

ENV TZ=Asia/Tokyo
```

> **注意**: CronJob（schedulers）はスケジュールが UTC で定義されているため、  
> `TZ=Asia/Tokyo` を設定した場合は Kubernetes の CronJob の `schedule` を JST 換算に修正すること。

---

## 3. 最低限必要なコマンドの導入方針

### 基本方針

本番イメージに不要なツールを含めるとイメージサイズ増大・攻撃対象領域の拡大につながる。  
**debug ツールは本番イメージに含めず、デバッグ時は専用の debug ステージを使用する。**

| ツール | 本番イメージ | debug ステージ | 用途 |
|---|---|---|---|
| `curl` | ❌（purge） | ✅ | HTTP 疎通確認・ヘルスチェック |
| `iputils-ping` | ❌ | ✅ | L3 疎通確認 |
| `dnsutils` | ❌ | ✅ | DNS 名前解決確認（`dig` / `nslookup`） |
| `net-tools` | ❌ | ✅ | ポート確認（`netstat`） |
| `procps` | ❌ | ✅ | プロセス確認（`ps` / `top`） |
| `vim` / `nano` | ❌ | ✅ | 設定ファイルの確認・編集 |
| `wget` | ❌ | ✅ | ダウンロード・疎通確認 |

### マルチステージでの debug ステージ追加例

本番イメージは最小のまま、デバッグ用途のステージを別途定義する。

```dockerfile
# -------------------------
# runtime: 本番ステージ（最小構成）
# -------------------------
FROM python:3.13-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=Asia/Tokyo \
    PATH="/workspace/backend/.venv/bin:${PATH}"

RUN apt-get update \
    && apt-get install -y --no-install-recommends tzdata \
    && ln -sf /usr/share/zoneinfo/Asia/Tokyo /etc/localtime \
    && echo "Asia/Tokyo" > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

# ... （アプリのコピー）

# -------------------------
# debug: デバッグ専用ステージ
# -------------------------
FROM runtime AS debug

# デバッグに必要なツールのみ追加（本番ビルドには含まれない）
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       curl \
       iputils-ping \
       dnsutils \
       net-tools \
       procps \
       vim \
    && rm -rf /var/lib/apt/lists/*
```

ビルド時に `--target` で切り替える:

```bash
# 本番ビルド（debug ツールなし）
docker build --target runtime -f docker/api.Dockerfile -t app-api:prod .

# デバッグビルド（debug ツールあり）
docker build --target debug -f docker/api.Dockerfile -t app-api:debug .
```

---

## 4. まとめ：runtime ステージへの推奨追加

各 Dockerfile（API・ワーカー・スケジューラなど）の  
runtime ステージに追加すべき最低限の設定:

```dockerfile
# ① ロケール・タイムゾーン
RUN apt-get update \
    && apt-get install -y --no-install-recommends tzdata \
    && ln -sf /usr/share/zoneinfo/Asia/Tokyo /etc/localtime \
    && echo "Asia/Tokyo" > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=Asia/Tokyo

# ② 非 root ユーザーで実行（セキュリティ強化）
RUN groupadd --gid 1000 appuser \
    && useradd --uid 1000 --gid appuser --no-create-home appuser

# ... （アプリのコピー）

USER appuser
```

### nginx（web.Dockerfile）への追加

```dockerfile
# ロケール・タイムゾーン（Alpine）
RUN apk add --no-cache tzdata \
    && cp /usr/share/zoneinfo/Asia/Tokyo /etc/localtime \
    && echo "Asia/Tokyo" > /etc/timezone

ENV LANG=C.UTF-8 \
    TZ=Asia/Tokyo
```

---

## 5. その他のお作法チェックリスト

| 項目 | 推奨 | 備考 |
|---|---|---|
| マルチステージビルド | ✅ 必須 | builder / runtime を分離し runtime イメージを最小化する |
| ベースイメージのタグ固定 | ✅ 推奨 | `latest` を避け `python:3.13.3-slim-bookworm` のように固定する |
| `--no-install-recommends` | ✅ 必須 | 不要なパッケージを除外してイメージを軽量化する |
| `rm -rf /var/lib/apt/lists/*` | ✅ 必須 | apt キャッシュを削除してレイヤーサイズを削減する |
| `PYTHONDONTWRITEBYTECODE=1` | ✅ Python のみ | `.pyc` ファイルをコンテナに書き込まない |
| `PYTHONUNBUFFERED=1` | ✅ Python のみ | stdout/stderr をバッファリングせず即時出力する |
| 非 root ユーザー実行 | ✅ 推奨 | `USER appuser` で最小権限化する |
| `EXPOSE` の明示 | ✅ 必須 | ドキュメント目的。実際のポート開放は Kubernetes Service / ACA で制御する |
| `.dockerignore` の整備 | ✅ 必須 | `node_modules` / `.venv` / `.git` / `.env` を除外する |
| `COPY` の順序最適化 | ✅ 推奨 | 変更頻度が低いファイル（pyproject.toml 等）を先にコピーしてキャッシュを活かす |

