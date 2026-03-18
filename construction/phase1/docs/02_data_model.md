# データモデル設計：Phase 1（MVP）

## ER図（テキスト形式）

```
[owners] 1 ──── * [restaurants] 1 ──── * [kampa_slots]
                                              │
[parent_users] 1 ──── * [children]            │
     │                                        │
     └──────────── * [entries] * ─────────── 1┘
                        │
                   [payments] 1
```

### リレーション概要

| 関係 | 説明 |
|------|------|
| owners → restaurants | 1人のオーナーが複数店舗を管理 |
| restaurants → kampa_slots | 1店舗が複数のカンパ枠を登録 |
| parent_users → children | 1人の親が複数の子供情報を登録 |
| parent_users → entries | 1人の親が複数のカンパ枠にエントリー |
| kampa_slots → entries | 1つのカンパ枠に複数のエントリー |
| entries → payments | 1エントリーに1決済レコード |

---

## テーブル定義

### owners（飲食店オーナー）

| カラム名 | 型 | 制約 | 説明 |
|---------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | オーナーID |
| email | TEXT | NOT NULL, UNIQUE | メールアドレス |
| password_hash | TEXT | NOT NULL | パスワードハッシュ（werkzeug） |
| name | TEXT | NOT NULL | 代表者名 |
| phone | TEXT | NOT NULL | 電話番号 |
| is_verified | INTEGER | DEFAULT 0 | メール認証済みフラグ（0/1） |
| verification_token | TEXT | | メール認証用トークン |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 作成日時 |

---

### restaurants（店舗）

| カラム名 | 型 | 制約 | 説明 |
|---------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 店舗ID |
| owner_id | INTEGER | FK → owners.id, NOT NULL | オーナーID |
| name | TEXT | NOT NULL | 店舗名 |
| address | TEXT | NOT NULL | 住所 |
| area | TEXT | | エリア（例：世田谷区、渋谷区） |
| description | TEXT | | 店舗紹介文 |
| stroller_ok | INTEGER | DEFAULT -1 | ベビーカー入店可否（1=可/0=不可/-1=不明） |
| private_room | INTEGER | DEFAULT -1 | 個室・半個室の有無 |
| nursing_room | INTEGER | DEFAULT -1 | 授乳室の有無 |
| diaper_changing | INTEGER | DEFAULT -1 | おむつ交換台の有無 |
| elevator | INTEGER | DEFAULT -1 | エレベーターの有無 |
| floor | INTEGER | | 階数 |
| kids_chair | INTEGER | DEFAULT -1 | キッズチェアの有無 |
| kids_tableware | INTEGER | DEFAULT -1 | 子供食器の有無 |
| allergy_support | INTEGER | DEFAULT -1 | アレルギー対応可否 |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 作成日時 |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 更新日時 |

**インフラ情報フラグの値**: 1=あり（可）、0=なし（不可）、-1=不明

---

### kampa_slots（カンパ枠）

| カラム名 | 型 | 制約 | 説明 |
|---------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | カンパ枠ID |
| restaurant_id | INTEGER | FK → restaurants.id, NOT NULL | 店舗ID |
| event_date | DATE | NOT NULL | 開催日 |
| start_time | TIME | NOT NULL | 開始時刻 |
| end_time | TIME | NOT NULL | 終了時刻 |
| max_groups | INTEGER | NOT NULL | 最大受け入れ組数 |
| min_groups | INTEGER | NOT NULL | 最低遂行組数（2〜10） |
| deadline | DATETIME | NOT NULL | 成立期限（開催日前日23:59以前） |
| course_name | TEXT | NOT NULL | コース名 |
| course_description | TEXT | NOT NULL | コース内容（テキスト） |
| adult_price | INTEGER | NOT NULL | 大人1名あたりのコース料金（円） |
| child_price | INTEGER | NOT NULL | 子供1名あたりのコース料金（円） |
| status | TEXT | NOT NULL, DEFAULT 'open' | ステータス（後述） |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 作成日時 |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 更新日時 |

#### ステータス遷移

| status | 説明 | 遷移条件 |
|--------|------|---------|
| `open` | 募集中 | 初期値。親ユーザーの一覧に表示される |
| `fulfilled` | 成立 | 最低組数到達。決済確定処理が実行される |
| `expired` | 不成立（期限切れ） | 成立期限到達時に最低組数未達 |
| `cancelled` | 取り消し | 飲食店オーナーによる手動取り消し |

---

### parent_users（親ユーザー）

| カラム名 | 型 | 制約 | 説明 |
|---------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 親ユーザーID |
| email | TEXT | NOT NULL, UNIQUE | メールアドレス |
| password_hash | TEXT | NOT NULL | パスワードハッシュ（werkzeug） |
| name | TEXT | NOT NULL | 氏名 |
| is_verified | INTEGER | DEFAULT 0 | メール認証済みフラグ（0/1） |
| verification_token | TEXT | | メール認証用トークン |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 作成日時 |

---

### children（子供情報）

| カラム名 | 型 | 制約 | 説明 |
|---------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 子供ID |
| parent_user_id | INTEGER | FK → parent_users.id, NOT NULL | 親ユーザーID |
| age_range | TEXT | NOT NULL | 年齢帯（後述の選択肢） |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 作成日時 |

#### age_range の選択肢

| 値 | 表示ラベル |
|----|----------|
| `0-2` | 0〜2歳 |
| `3-5` | 3〜5歳 |
| `6-8` | 6〜8歳 |
| `9-11` | 9〜11歳 |

---

### entries（エントリー）

| カラム名 | 型 | 制約 | 説明 |
|---------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | エントリーID |
| kampa_slot_id | INTEGER | FK → kampa_slots.id, NOT NULL | カンパ枠ID |
| parent_user_id | INTEGER | FK → parent_users.id, NOT NULL | 親ユーザーID |
| adult_count | INTEGER | NOT NULL | 参加大人人数 |
| child_count | INTEGER | NOT NULL | 参加子供人数 |
| total_amount | INTEGER | NOT NULL | 合計金額（大人料金×人数 + 子供料金×人数） |
| status | TEXT | NOT NULL, DEFAULT 'pending' | エントリーステータス（後述） |
| policy_agreed | INTEGER | NOT NULL, DEFAULT 0 | キャンセルポリシー同意フラグ |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | エントリー日時 |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 更新日時 |

#### ステータス遷移

| status | 説明 | 遷移条件 |
|--------|------|---------|
| `pending` | エントリー中（仮決済済み） | エントリー完了時 |
| `confirmed` | 決済確定（成立） | カンパ枠が `fulfilled` に遷移した時 |
| `cancelled_by_user` | ユーザーキャンセル | 親ユーザーが成立後にキャンセル |
| `cancelled_expired` | 不成立による自動キャンセル | カンパ枠が `expired` に遷移した時 |
| `cancelled_by_owner` | 飲食店取り消し | カンパ枠が `cancelled` に遷移した時 |

#### UNIQUE制約

`(kampa_slot_id, parent_user_id)` の組み合わせで UNIQUE — 同一枠への重複エントリーを防止

---

### payments（決済 — モック）

| カラム名 | 型 | 制約 | 説明 |
|---------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 決済ID |
| entry_id | INTEGER | FK → entries.id, NOT NULL, UNIQUE | エントリーID |
| amount | INTEGER | NOT NULL | 決済金額（円） |
| platform_fee | INTEGER | NOT NULL | プラットフォーム手数料（10%） |
| restaurant_amount | INTEGER | NOT NULL | 店舗入金額（amount - platform_fee） |
| status | TEXT | NOT NULL, DEFAULT 'authorized' | 決済ステータス（後述） |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 作成日時 |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 更新日時 |

#### ステータス遷移

| status | 説明 | 遷移条件 |
|--------|------|---------|
| `authorized` | 仮決済（オーソリ） | エントリー時 |
| `captured` | 決済確定（キャプチャ） | カンパ成立時 |
| `voided` | オーソリ解除（不成立） | カンパ不成立時 |
| `refunded_full` | 全額返金 | 前日より前のキャンセル |
| `refunded_partial` | 50%返金 | 前日キャンセル |
| `no_refund` | 返金なし | 当日キャンセル |

---

## 金額計算ロジック

### エントリー時の合計金額

```
total_amount = (adult_price × adult_count) + (child_price × child_count)
```

### 決済レコードの金額内訳

```
platform_fee = total_amount × 0.10  (10% 切り捨て)
restaurant_amount = total_amount - platform_fee
```

### キャンセル時の返金額

| 条件 | 返金額 |
|------|--------|
| 開催日の前日より前にキャンセル | total_amount（全額） |
| 開催日の前日にキャンセル | total_amount × 0.50（50%） |
| 開催日の当日にキャンセル | 0円（返金なし） |

---

## init_db.py で実行するCREATE TABLE文（参考）

```sql
CREATE TABLE IF NOT EXISTS owners (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    is_verified INTEGER DEFAULT 0,
    verification_token TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS restaurants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    address TEXT NOT NULL,
    area TEXT,
    description TEXT,
    stroller_ok INTEGER DEFAULT -1,
    private_room INTEGER DEFAULT -1,
    nursing_room INTEGER DEFAULT -1,
    diaper_changing INTEGER DEFAULT -1,
    elevator INTEGER DEFAULT -1,
    floor INTEGER,
    kids_chair INTEGER DEFAULT -1,
    kids_tableware INTEGER DEFAULT -1,
    allergy_support INTEGER DEFAULT -1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES owners(id)
);

CREATE TABLE IF NOT EXISTS kampa_slots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER NOT NULL,
    event_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    max_groups INTEGER NOT NULL,
    min_groups INTEGER NOT NULL CHECK(min_groups >= 2 AND min_groups <= 10),
    deadline DATETIME NOT NULL,
    course_name TEXT NOT NULL,
    course_description TEXT NOT NULL,
    adult_price INTEGER NOT NULL,
    child_price INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
);

CREATE TABLE IF NOT EXISTS parent_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    name TEXT NOT NULL,
    is_verified INTEGER DEFAULT 0,
    verification_token TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS children (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_user_id INTEGER NOT NULL,
    age_range TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_user_id) REFERENCES parent_users(id)
);

CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kampa_slot_id INTEGER NOT NULL,
    parent_user_id INTEGER NOT NULL,
    adult_count INTEGER NOT NULL,
    child_count INTEGER NOT NULL,
    total_amount INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    policy_agreed INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (kampa_slot_id) REFERENCES kampa_slots(id),
    FOREIGN KEY (parent_user_id) REFERENCES parent_users(id),
    UNIQUE(kampa_slot_id, parent_user_id)
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_id INTEGER NOT NULL UNIQUE,
    amount INTEGER NOT NULL,
    platform_fee INTEGER NOT NULL,
    restaurant_amount INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'authorized',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (entry_id) REFERENCES entries(id)
);
```

---

*作成日：2026-03-17*
