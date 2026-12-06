# DBスキーマ設計書 記述ルール

AIは以下のMarkdownフォーマットをコピーして、DBスキーマ設計書（例：`10_db_schema.md`）を作成せよ。
本ルールは**成果物（設計書）の書き方**を定める。DB設計そのものの規約（命名・データ型・アンチパターン等）は [`db_schema_rule.md`](db_schema_rule.md) に従うこと。

## 記載方針（重要）

- **実装・DDLを正とする**。テーブル・カラム・型・NULL可否・既定値・制約は、本番／対象環境の **DDLダンプ** または **ORMモデル**（マイグレーション適用後の状態）から写す。推測で埋めない。
- **反映元を必ず明記する**。ヘッダに「更新日・対象・反映元（DDLダンプのパス or ORMディレクトリ）・適用済みマイグレーション範囲」を記載し、いつ時点の何を写したかを追跡可能にする。
- **全体像 → 関係 → 詳細の順で書く**。①命名規約 → ②テーブル一覧 → ③ドメイン別ER関係 → ④テーブル定義詳細 → ⑤インデックス／外部キー／ビュー → ⑥ORM対応表 → ⑦注意事項、の順を守る。
- **情報は表形式で書く**。カラム定義・一覧・制約は箇条書きに散らさず、後述の各テーブル書式に統一する。
- **ER図は mermaid `erDiagram` で、ドメイン単位に分割**して描く（全テーブルを1枚に詰め込まない）。図の直後に「関連の説明」表を添え、各リレーションの意味（多重度・結合キー・NOT NULL可否）を言語化する。
- **コード値は定義表を必ず添える**。`role_id`・`status`・区分コード等、値に意味があるカラムは「値→意味」の対応表を書き、マジックナンバーを放置しない。
- **監査列はまとめてよい**。全テーブル共通の `created_at`〜`deleted_by`（作成/更新/削除の日時・種別・実行者）は、詳細表で1行に集約（例：`created_at`〜`deleted_by` ／ 監査列）してよい。ただし NULL可否がグループで異なる場合（created/updated=NOT NULL、deleted=NULL許容 等）はその旨を注記する。
- **PK/UNIQUE/FK/INDEX は詳細表の「備考」に明示**し、さらにインデックス・外部キーは末尾に一覧表として再掲する（横断的に参照できるように）。
- **DBMSに依存する表記は実DBに合わせる**。型（`bigint`/`uniqueidentifier`/`bit`/`nvarchar` 等）・既定関数（`newid()`/`now()` 等）・スキーマ名（`dbo`/`public` 等）は対象DBMSの実値で書く。
- **DBにあるがアプリ未使用のテーブルは隠さず明記**する。残置・無効化・削除予定のテーブルは専用節に理由付きで列挙する。

---

## 記載フォーマット（コピペ用）

````
# DB スキーマ定義

- 更新日：YYYY/MM/DD
- 対象: <プロダクト名> バックエンド（`<ORMモデルのディレクトリ>`）
- 反映元: <環境名> の DDL ダンプ `<ダンプファイルのパス>`
- 適用済みマイグレーション: v<n>〜v<m>（v<x>以降は準備済み・未適用 等）

---

## 命名規約

| プレフィックス | 意味 | 例 |
|---|---|---|
| `m_` | マスタ系テーブル | `m_users`, `m_roles` |
| `t_` | トランザクション系テーブル | `t_sessions`, `t_meetings` |
| なし | ユーティリティ | `alembic_version` |

> 命名規約を導入したマイグレーション等、補足があれば引用で添える。

---

## テーブル一覧（N テーブル + M ビュー）

| スキーマ | カテゴリ | テーブル名 | 主キー | 説明 |
|---|---|---|---|---|
| `dbo` | 認証・権限 | `m_users` | `user_id` (bigint IDENTITY) | ユーザー本体 |
| `dbo` | ○○ | `t_xxx` | `xxx_id` (uniqueidentifier) | ○○ |

**ビュー（M 件）**: `dbo.v_xxx` / `sys.xxx`（システム）

---

## <カテゴリ名>テーブルの ER 関係

```mermaid
erDiagram
    m_users {
        bigint user_id PK
        varchar email UK
        bit is_deleted
    }
    m_group_users {
        int group_user_id PK
        bigint user_id FK
        int role_id FK
    }
    m_users ||--o{ m_group_users : "user_id"
    m_roles ||--o{ m_group_users : "role_id"
```

### 関連の説明

| 関連 | 意味 |
|------|------|
| `m_users` ←→ `m_group_users` ←→ `m_groups` | 1ユーザーは複数グループに所属（多対多）。結合は `user_id` / `group_id` |
| `m_group_users` → `m_roles` | 各所属にロールを割当（`role_id` NOT NULL） |

### コード値の定義（`<テーブル>.<カラム>`）

| 値 | 名称 | 意味 |
|---|---|---|
| 0 | `system_admin` | システム全体の管理。全レコード参照可 |
| 1 | `admin` | グループ管理・ユーザー管理 |

---

## テーブル定義詳細

### <スキーマ>.<テーブル名>

| カラム | 型 | NULL | 既定 | 備考 |
|---|---|---|---|---|
| `xxx_id` | bigint IDENTITY(1,1) | NOT NULL | — | **PK** |
| `email` | varchar(255) | NOT NULL | — | UNIQUE（`UQ_users_email`） |
| `parent_id` | bigint | NULL | — | FK→m_xxx(xxx_id)（自己参照） |
| `is_deleted` | bit | NOT NULL | `0` | |
| `created_at`〜`deleted_by` | — | — | — | 監査列（created/updated=NOT NULL、deleted=NULL許容） |

（テーブルごとに同じ書式で繰り返す。列が少ないテーブルは「既定」列を省略してもよい）

---

## インデックス

| index 名 | 対象 |
|---|---|
| `UQ_users_email` | `dbo.m_users(email)` UNIQUE |
| `IX_xxx_yyy` | `dbo.t_xxx(yyy)` |

---

## 外部キー

| FK 名 | 参照元 → 参照先 |
|---|---|
| `FK_group_users_users` | `m_group_users.user_id` → `m_users.user_id` |
| `FK_groups_parent` | `m_groups.parent_id` → `m_groups.group_id`（自己参照） |

---

## ビュー

| ビュー | 定義 |
|---|---|
| `dbo.v_xxx` | 結合元・結合キー・絞り込み（`is_deleted=0` 等）・公開列を記載 |

---

## ORM モデル対応表

| ORM クラス | ファイル | `__tablename__` | スキーマ |
|---|---|---|---|
| `User` | `auth/user.py` | `m_users` | 動的（`resolved_db_schema`） |
| `Meeting` | `meetings/meeting.py` | `t_meetings` | `dbo` |

> 「動的」= `settings.resolved_db_schema`（通常 `dbo`／`public`）等、スキーマ解決の仕組みを注記。

---

## 注意事項

- モデルに列として残るがマスタが無い ID、型変更・列追加を伴ったマイグレーションの意図など、DDLだけでは読み取れない設計判断を箇条書きで補足する。

---

## DB に存在するがアプリ未使用のテーブル

| スキーマ | テーブル名 | 備考 |
|---|---|---|
| `audit` | `xxx_logs` | ORM・サービス層は存在するが書き込み no-op で無効化中。0レコード |
| `dbo` | `xxx_backup_YYYYMMDD` | 本番のみ残置。v<n>で削除予定 |
````

---

## 補足

- **ER図のドメイン分割**：認証・権限／業務エンティティ／外部連携 のように、関連の強いテーブル群でまとめる。1ドメイン5〜7テーブルを目安に、`erDiagram` を複数枚に分ける。
- **mermaid の属性記法**：`<型> <カラム名> <PK|FK|UK>` の順。多重度は `||--o{`（1対多）・`}o--o{`（多対多、中間テーブル経由なら中間を明示）等、実際のカーディナリティに合わせる。
- **監査列の集約表記**：`created_at`〜`deleted_by` のように範囲でまとめる場合、型・NULL列は「—」で省き、備考に「監査列」＋NULL可否の差分だけを書く。
- **「型」列の表記ゆれを避ける**：`IDENTITY(1,1)` や `(MAX)` 等の修飾は DDL 準拠で統一する。
- **一覧と詳細の整合**：テーブル一覧・詳細・インデックス・外部キー・ORM対応表の間でテーブル名／カラム名が食い違わないこと（同一綴りで統一）。
- **反映元の鮮度**：DDLダンプから起こした場合はダンプ日時を、ORMから起こした場合は対象コミット／適用済みマイグレーションを明記し、「いつ時点のスキーマか」を必ず残す。
