# robot対応と検索エンジン削除申請

業務システムのため、検索エンジンへの掲載を全面拒否する対策を実施。
このメモは (1) 実装済み robot 対応の内容と修正箇所、(2) すでにインデックス済みページを消すための削除申請手順、をまとめる。

---

## 1. robot対応

- 目的: 検索エンジンのクローラーに対し、システム全体を **インデックス拒否（noindex）・クロール拒否（nofollow / Disallow）** する。
  HTTPヘッダー・HTMLメタ・robots.txt の3手法を、フロント/バックエンド双方に多重適用。

### 修正箇所

| レイヤー | 手段 | 対象 | ファイル |
|---|---|---|---|
| Backend | `X-Robots-Tag: noindex, nofollow` HTTPヘッダー | 全APIレスポンス | `apps/backend/app/main.py` |
| Backend | `/robots.txt` エンドポイント（全拒否を返す） | クローラー | `apps/backend/app/main.py` |
| Frontend | `<meta name="robots" content="noindex, nofollow">` | 全HTMLページ | `apps/frontend/app/root.tsx` |
| Frontend | 静的 `public/robots.txt`（新規） | クローラー | `apps/frontend/public/robots.txt` |

#### Backend: 全レスポンスに拒否ヘッダー付与（HTTPミドルウェア）

```python
@app.middleware("http")
async def add_robots_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Robots-Tag"] = "noindex, nofollow"
    return response
```
※ import追加: `from fastapi import FastAPI, Request` / `from fastapi.responses import Response`

#### Backend: robots.txt エンドポイント

```python
@app.get("/robots.txt", include_in_schema=False)
async def robots_txt() -> Response:
    return Response(content="User-agent: *\nDisallow: /\n", media_type="text/plain")
```

#### Frontend: 共通レイアウトの `<head>` に meta タグ（`app/root.tsx`）

```tsx
<meta name="robots" content="noindex, nofollow" />
```

#### Frontend: 静的 robots.txt（`public/robots.txt`）

```
User-agent: *
Disallow: /
```

### （任意）配信層（nginx等）での二重防御

配信層に nginx 等を挟む構成の場合、保険としてレスポンスヘッダーで `X-Robots-Tag` を
付与できる。アプリ側（Backend の `X-Robots-Tag` / Frontend の meta）で対応済みのため必須ではないが、
配信層を必ず通る経路に一段入れておくと取りこぼしを防げる。

nginx の場合の設定例:

```nginx
add_header X-Robots-Tag "noindex, nofollow" always;
```

> 注: nginx を使うかどうかはプロジェクトの配信構成によって異なるため、リポジトリには含めていない。
> 上記の構成を採用する場合に各プロジェクト側で追加する想定。

### （補足）SSR:false 構成での meta の扱い

Frontend は `ssr: false`（SPAモード）構成だが、`<meta name="robots">` は route の `meta` export ではなく
`app/root.tsx` の `Layout` の `<head>` に**静的要素として直書き**しているため、`react-router build` 時に
`build/client/index.html` へ prerender される。JS を実行しないクローラーでもビルド後HTMLから読める。

確認方法（ビルド後）:

```bash
pnpm --dir apps/frontend build
grep -o '<meta name="robots"[^>]*>' apps/frontend/build/client/index.html
# => <meta name="robots" content="noindex, nofollow"/>
```

---

## 2. 検索エンジンからの削除申請

上記 robot 対応は「今後インデックスされない」ための予防策。
**すでにインデックス済みのページを消すには、別途削除申請が必要。**

### 前提: 削除される仕組み

削除申請ツールで消すには、対象ページが以下いずれかであること。
- ページ自体が 404 / 410 を返す（削除済み）
- `noindex` が付いている（今回対応済み。ただしクローラーがそのページを再取得できること が条件）
- パスワード等で認証保護されている

> ⚠️ 重要: `robots.txt` で `Disallow: /` を掛けると、クローラーがページ本文にアクセスできず、
> そこに付けた `noindex` を **読めなくなる** ため、かえって既存インデックスが消えにくくなる。
> 既存インデックスを消したい期間は robots.txt の全拒否を一時的に緩めて `noindex` を読ませるのが Google 公式推奨。

### 2-1. Google（Google Search Console）

事前準備: サイト（ドメイン）の所有権確認が必要。

- **一時的な削除（約6ヶ月・応急処置）**
  Search Console → 「削除」→「新しいリクエスト」→ URL / プレフィックス指定。
  あくまで一時的。裏でページを `noindex` か 404 にしておかないと期限後に復活する。
- **恒久的な削除**
  上記の一時削除で即座に検索結果から隠しつつ、ページ側を `noindex`（robots.txt でブロックしない状態で）
  または 404 / 410 にしておく。次回クロールで恒久的に除外される。
  なお 404（Not Found）より **410（Gone）** の方が、クローラーが「恒久的に削除された」と解釈するためインデックスからの除外が速い。
- **所有権がない / 他サイトに載っている場合**
  「古いコンテンツの削除ツール（Refresh Outdated Content）」で申請可能。
  https://search.google.com/search-console/remove-outdated-content

### 2-2. Bing（Bing Webmaster Tools）

- サイト所有権を確認後、**URL Removal（Block URLs）** ツールで URL 単位 / ディレクトリ単位で削除申請。
- 所有権がない場合は「Content Removal Tool」で 404 済み・古いキャッシュの削除を申請可能。

### 2-3. その他

- **Yahoo! JAPAN**: 検索エンジンは Google 提供のため、Google 側対応で連動。
- **DuckDuckGo 等**: 主に Bing のインデックスを利用するため Bing 側対応でカバー。

### 推奨手順（このシステムの場合）

1. Google / Bing それぞれで所有権確認（Search Console / Webmaster Tools 登録）
2. `robots.txt` の全拒否を一時的に外す（`noindex` を読ませるため）か、対象を 410 応答にする
   - このとき **バックエンド（`apps/backend`）とフロントエンド（`apps/frontend/public/robots.txt`）の両方**を緩める。
     フロント側の robots.txt を戻し忘れると、root.tsx の meta `noindex` がクローラーに読まれず削除が進まない。
3. 各ツールで削除リクエストを送信
4. インデックスから消えたことを確認後、`robots.txt` の全拒否を元に戻す（フロント・バックエンド両方）
5. 以降は今回の `noindex` / robots.txt で新規インデックスを予防

### 確認方法

- `site:対象ドメイン` で検索すると、現在インデックスされているページを確認できる。
  まずこれで実際に登録済みか確認するのが最初の一手。
