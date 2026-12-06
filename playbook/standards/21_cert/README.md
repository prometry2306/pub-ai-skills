# クライアント証明書（mTLS）の作成と配布の手順

Application Gateway などで、クライアント証明書による相互 TLS（mTLS）を使うときの、証明書の作り方と、ファイルの取り扱いをまとめる。
ここに書いたコマンドは、`openssl` を使った一例。環境ごとに `stg`（ステージング）と `prod`（本番）を分けて作る。

## 全体の流れ

```
[1] プライベート CA の作成
      → ca-<env>.key   （CA 秘密鍵。厳重保管）
      → ca-<env>.pem   （CA 証明書。公開してよい）

[2] クライアント鍵と CSR の作成
      → client-<env>.key
      → client-<env>.csr

[3] CA でクライアント証明書を発行
      → client-<env>.crt

[4] クライアント証明書 + 秘密鍵 + CA 証明書を、1 つの PFX にまとめる
      → client-<env>-chain.pfx   （端末への配布用。パスワード付き）

アップロード先
  Application Gateway ← ca-<env>.pem             （mTLS の信頼する CA として登録）
  MDM（端末管理）     ← client-<env>-chain.pfx   （端末へ配布）
```

**Application Gateway に渡すのは、CA の公開証明書（`.pem`）だけ。CA 秘密鍵は、どこにもアップロードしない。**
PFX に CA 秘密鍵を入れて配ることも、しない（配った端末から、不正に証明書を発行できてしまう）。

## 手順（例）

```bash
ENV=stg   # または prod

# [1] CA（有効期間は約 10 年）
openssl genrsa -out ca-$ENV.key 4096
openssl req -x509 -new -sha256 -key ca-$ENV.key -days 3650 \
  -subj "/CN=Example Private CA ($ENV)" -out ca-$ENV.pem

# [2] クライアントの秘密鍵と CSR
openssl genrsa -out client-$ENV.key 2048
openssl req -new -key client-$ENV.key -subj "/CN=Example Client ($ENV)" -out client-$ENV.csr

# [3] CA で署名（有効期間 390 日。クライアント認証の用途を指定）
printf "extendedKeyUsage=clientAuth\n" > ext-$ENV.cnf
openssl x509 -req -sha256 -in client-$ENV.csr -CA ca-$ENV.pem -CAkey ca-$ENV.key \
  -CAcreateserial -days 390 -extfile ext-$ENV.cnf -out client-$ENV.crt

# [4] 配布用の PFX（クライアント証明書 + 秘密鍵 + CA 証明書）
#     PFX_PASSWORD は、環境変数で渡す（コマンドや履歴に値を残さない）
openssl pkcs12 -export -inkey client-$ENV.key -in client-$ENV.crt -certfile ca-$ENV.pem \
  -out client-$ENV-chain.pfx -passout env:PFX_PASSWORD
```

## 有効期間

| 証明書の種別 | 有効期間（例） | 備考 |
|---|---|---|
| CA ルート証明書 | 3650 日（約 10 年） | プライベート認証局 |
| クライアント証明書 | 390 日 | 期限前に更新する。更新の予定を運用カレンダーに入れる |

## ファイルの取り扱い

| ファイル | 種別 | 取り扱い |
|---|---|---|
| `ca-<env>.key` | CA 秘密鍵 | **配布禁止・厳重保管**（漏洩すると、不正に証明書を発行される）。リポジトリにコミットしない。可能なら、Key Vault や HSM で管理する |
| `ca-<env>.pem` | CA 証明書 | Application Gateway に、mTLS の信頼 CA として登録する。公開してよい |
| `client-<env>.key` | クライアント秘密鍵 | 中間生成物。PFX に含めたら、安全に削除する |
| `client-<env>.csr` | 署名要求 | 中間生成物。発行後は不要 |
| `client-<env>.crt` | クライアント証明書 | 中間生成物。PFX に含まれる |
| `client-<env>-chain.pfx` | 配布用 PFX | MDM から端末へ配布する。パスワード付き |

## PFX のパスワード

- パスワードは、**環境ごとに別の値**にする。強固なものを使い、文書やリポジトリには書かない。
- 保管は、Key Vault などの秘密情報の管理の仕組みで行う。
- 本番の PFX のパスワードは、検証環境と共有しない。漏洩の疑いがあるときは、証明書ごと再発行する。

## 共通のクライアント証明書を使うときの注意

全端末で 1 つの共通のクライアント証明書を使う設計は、運用が簡単だが、次の弱点がある。

- 1 台から証明書が漏れると、全端末の証明書を作り直す必要がある（端末ごとの失効ができない）。
- 紛失した端末だけを、通信から締め出せない。

端末の数が多いときや、端末の紛失・退職が頻繁なときは、端末ごと（または利用者ごと）に証明書を発行する方式を検討する（MDM の証明書配布の仕組み（SCEP など）の利用）。

## 運用の確認項目

- [ ] CA 秘密鍵が、配布物・リポジトリ・共有フォルダに含まれていない
- [ ] PFX のパスワードが、環境ごとに別で、秘密情報の管理の仕組みに保管されている
- [ ] クライアント証明書の更新の予定が、有効期間（390 日）より前に入っている
- [ ] Application Gateway の信頼 CA に、`.pem`（公開証明書）だけが登録されている
