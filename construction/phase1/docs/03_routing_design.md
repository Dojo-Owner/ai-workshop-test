# ルーティング設計：Phase 1（MVP）

## 概要

Flask Blueprint により3つのモジュールに分離する。

| Blueprint | プレフィックス | 対象ユーザー | ファイル |
|-----------|------------|-----------|---------|
| `auth` | `/auth/` | 共通（親・飲食店） | `blueprints/auth.py` |
| `parent` | `/` | 親ユーザー | `blueprints/parent.py` |
| `admin` | `/admin/` | 飲食店オーナー | `blueprints/admin.py` |

---

## Blueprint: auth（認証）

| # | メソッド | パス | 処理概要 | 認証 | テンプレート | 対応US |
|---|---------|------|---------|------|------------|--------|
| A1 | GET | `/auth/register/parent` | 親ユーザー登録フォーム表示 | 不要 | `auth/register_parent.html` | US-9.1 |
| A2 | POST | `/auth/register/parent` | 親ユーザー登録処理 → 確認メール送信 | 不要 | → リダイレクト `/auth/verify-sent` | US-9.1 |
| A3 | GET | `/auth/register/owner` | 飲食店オーナー登録フォーム表示 | 不要 | `auth/register_owner.html` | US-9.2 |
| A4 | POST | `/auth/register/owner` | 飲食店オーナー登録処理 → 確認メール送信 | 不要 | → リダイレクト `/auth/verify-sent` | US-9.2 |
| A5 | GET | `/auth/verify/<token>` | メール認証リンククリック → アカウント有効化 | 不要 | → リダイレクト（親: `/`、飲食店: `/admin/`） | US-9.1, 9.2 |
| A6 | GET | `/auth/verify-sent` | 「確認メールを送りました」画面 | 不要 | `auth/verify_sent.html` | US-9.1, 9.2 |
| A7 | GET | `/auth/login` | ログインフォーム表示 | 不要 | `auth/login.html` | US-9.3 |
| A8 | POST | `/auth/login` | ログイン処理（セッション発行） | 不要 | → リダイレクト（ユーザータイプに応じて） | US-9.3 |
| A9 | GET | `/auth/logout` | ログアウト処理（セッション破棄） | 要ログイン | → リダイレクト `/` | US-9.3 |

### セッション管理

ログイン成功時に `flask.session` へ以下を保存：

```python
session['user_id'] = user.id
session['user_type'] = 'parent' | 'owner'
```

`user_type` に応じて認証デコレータで親向け / 飲食店向けルートのアクセス制御を行う。

---

## Blueprint: parent（親ユーザー向け）

### カンパ枠の検索・閲覧（E1）

| # | メソッド | パス | 処理概要 | 認証 | テンプレート | 対応US |
|---|---------|------|---------|------|------------|--------|
| P1 | GET | `/` | カンパ枠一覧表示（募集中のみ、開催日昇順）。クエリパラメータでフィルタリング | 不要 | `parent/index.html` | US-1.1, 1.2 |
| P2 | GET | `/slots/<id>` | カンパ枠詳細表示（店舗情報・コース・エントリー状況） | 不要 | `parent/slot_detail.html` | US-1.3 |

#### P1 フィルタリングパラメータ

| パラメータ | 型 | 説明 |
|----------|------|------|
| `date` | DATE | 開催日 |
| `stroller` | 1/0 | ベビーカーOK |
| `private_room` | 1/0 | 個室あり |
| `age` | TEXT | 年齢帯（`preschool` = 未就学児向け / `elementary` = 小学生以上向け） |

### エントリー・決済・キャンセル（E2）

| # | メソッド | パス | 処理概要 | 認証 | テンプレート | 対応US |
|---|---------|------|---------|------|------------|--------|
| P3 | GET | `/slots/<id>/entry` | エントリーフォーム（人数選択・ポリシー同意・カード入力モック） | 要：親 | `parent/entry_form.html` | US-2.1 |
| P4 | POST | `/slots/<id>/entry` | エントリー処理（仮決済モック実行・entry/payment レコード作成・メール送信） | 要：親 | → リダイレクト `/entries/<entry_id>/complete` | US-2.1 |
| P5 | GET | `/entries/<id>/complete` | エントリー完了画面 | 要：親（本人） | `parent/entry_complete.html` | US-2.1 |
| P6 | GET | `/entries/<id>` | 予約確認ページ（成立後の詳細情報） | 要：親（本人） | `parent/reservation.html` | US-3.1 |
| P7 | POST | `/entries/<id>/cancel` | キャンセル申請処理（返金計算・ステータス更新・メール送信） | 要：親（本人） | → リダイレクト `/entries/<id>/cancelled` | US-2.4 |
| P8 | GET | `/entries/<id>/cancelled` | キャンセル完了画面 | 要：親（本人） | `parent/cancel_complete.html` | US-2.4 |

### マイページ

| # | メソッド | パス | 処理概要 | 認証 | テンプレート | 対応US |
|---|---------|------|---------|------|------------|--------|
| P9 | GET | `/mypage` | マイページ（プロフィール・子供情報表示） | 要：親 | `parent/mypage.html` | — |

---

## Blueprint: admin（飲食店管理画面）

### 店舗管理（E6）

| # | メソッド | パス | 処理概要 | 認証 | テンプレート | 対応US |
|---|---------|------|---------|------|------------|--------|
| D1 | GET | `/admin/` | 管理画面トップ（店舗一覧） | 要：飲食店 | `admin/index.html` | — |
| D2 | GET | `/admin/restaurants/new` | 店舗新規登録フォーム | 要：飲食店 | `admin/restaurant_form.html` | US-6.1 |
| D3 | POST | `/admin/restaurants/new` | 店舗登録処理 | 要：飲食店 | → リダイレクト `/admin/restaurants/<id>` | US-6.1 |
| D4 | GET | `/admin/restaurants/<id>` | 店舗詳細（インフラ情報・カンパ枠一覧） | 要：飲食店（所有者） | `admin/restaurant_detail.html` | US-6.1 |
| D5 | GET | `/admin/restaurants/<id>/edit` | 店舗情報・インフラ情報編集フォーム | 要：飲食店（所有者） | `admin/restaurant_edit.html` | US-6.1 |
| D6 | POST | `/admin/restaurants/<id>/edit` | 店舗情報更新処理 | 要：飲食店（所有者） | → リダイレクト `/admin/restaurants/<id>` | US-6.1 |

### カンパ枠管理（E6）

| # | メソッド | パス | 処理概要 | 認証 | テンプレート | 対応US |
|---|---------|------|---------|------|------------|--------|
| D7 | GET | `/admin/restaurants/<rid>/slots/new` | カンパ枠登録フォーム | 要：飲食店（所有者） | `admin/slot_form.html` | US-6.2 |
| D8 | POST | `/admin/restaurants/<rid>/slots/new` | カンパ枠登録処理 | 要：飲食店（所有者） | → リダイレクト `/admin/restaurants/<rid>/slots/<id>` | US-6.2 |
| D9 | GET | `/admin/restaurants/<rid>/slots/<id>` | カンパ枠詳細（エントリー状況確認） | 要：飲食店（所有者） | `admin/slot_detail.html` | US-6.2 |
| D10 | POST | `/admin/restaurants/<rid>/slots/<id>/cancel` | カンパ枠取り消し処理（エントリー者へ通知） | 要：飲食店（所有者） | → リダイレクト `/admin/restaurants/<rid>` | — |

---

## 認証デコレータ

```python
def login_required(f):
    """ログイン必須"""

def parent_required(f):
    """親ユーザーのみアクセス可"""

def owner_required(f):
    """飲食店オーナーのみアクセス可"""

def own_entry_required(f):
    """自分のエントリーのみアクセス可"""

def own_restaurant_required(f):
    """自分の店舗のみアクセス可"""
```

---

## ルート数サマリー

| Blueprint | ルート数 |
|-----------|--------|
| auth | 9 |
| parent | 9 |
| admin | 10 |
| **合計** | **28** |

---

*作成日：2026-03-17*
