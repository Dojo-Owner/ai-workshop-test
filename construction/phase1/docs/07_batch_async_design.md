# バッチ処理・非同期処理設計：Phase 1（MVP）

## 概要

MVP（ワークショップ用途）では、外部のジョブキューやタスクスケジューラは導入せず、シンプルなアプローチで非同期処理を実現する。

---

## 処理一覧

| # | 処理名 | トリガー | タイミング | 方式 |
|---|--------|---------|----------|------|
| B1 | カンパ成立判定 | エントリー追加 | リクエスト同期 | エントリー処理の末尾で即時判定 |
| B2 | カンパ不成立判定 | 成立期限到来 | 定期バッチ | `check_deadlines.py` を手動実行 |
| B3 | メール送信 | 各種イベント | リクエスト同期 | flask-mail で同期送信 |

---

## B1: カンパ成立判定（リクエスト同期）

エントリー処理（POST `/slots/<id>/entry`）の末尾で、該当カンパ枠のエントリー数が `min_groups` に達しているかを即時チェックする。

### 処理フロー

```
[エントリー処理]
    │
    ├─ entries テーブルに INSERT
    ├─ payments テーブルに INSERT (authorized)
    │
    ├─ SELECT COUNT(*) FROM entries
    │  WHERE kampa_slot_id = ? AND status = 'pending'
    │
    ├─ IF count >= min_groups:
    │     ├─ kampa_slots.status → 'fulfilled'
    │     ├─ 全 entries.status → 'confirmed'
    │     ├─ 全 payments.status → 'captured'
    │     ├─ 親ユーザーへ成立メール送信（M4 × 全員分）
    │     └─ 飲食店へ成立メール送信（M5）
    │
    └─ エントリー確認メール送信（M3）
```

### 注意点
- SQLiteの同時書き込み制限があるが、ワークショップ用途では同時エントリーは発生しない前提
- 成立判定は排他制御なしで実装する

---

## B2: カンパ不成立判定（定期バッチ）

成立期限を過ぎた `open` ステータスのカンパ枠を検索し、不成立処理を実行する。

### バッチスクリプト: `check_deadlines.py`

```python
"""
成立期限切れのカンパ枠を検索し、不成立処理を実行する。
手動実行: python check_deadlines.py
"""

# 1. 成立期限 < 現在日時 AND status = 'open' のカンパ枠を全件取得
# 2. 各枠に対して:
#    a. kampa_slots.status → 'expired'
#    b. 全 entries.status → 'cancelled_expired'
#    c. 全 payments.status → 'voided'
#    d. 親ユーザーへ不成立メール送信（M6 × 全員分）
#    e. 飲食店へ不成立メール送信（M7）
# 3. 処理件数をログ出力
```

### 実行方法

ワークショップ環境のため、自動スケジュール実行は行わない。講師またはデモ担当者が手動で実行する。

```bash
python check_deadlines.py
```

### 本番運用を想定する場合の拡張
- cron ジョブまたは GitHub Actions のスケジュール実行で定期的に起動（例：毎時0分）
- APScheduler（Pythonスケジューラライブラリ）を Flask アプリに組み込む方法もある

---

## B3: メール送信（リクエスト同期）

### 方式

flask-mail の `send()` をリクエスト処理中に同期的に呼び出す。

### 理由
- ワークショップ用途のため送信量は極少
- 外部キュー（Celery/Redis等）の導入はオーバースペック
- Gmail SMTPのレスポンスは通常1〜3秒で、UX上許容範囲

### 送信ヘルパー: `utils/mail.py`

```python
def send_email(to, subject, template, **kwargs):
    """メール送信の共通ヘルパー"""
    # 1. Jinja2テンプレートからHTML本文を生成
    # 2. flask-mail の Message オブジェクトを生成
    # 3. mail.send() で同期送信
    # 4. 送信失敗時はログ出力（エラーを握りつぶして処理を継続）
```

### エラーハンドリング
- メール送信失敗時、ユーザーへのエラー表示は行わない（エントリー処理自体は成功させる）
- 送信失敗はコンソールにログ出力する
- ワークショップ環境でGmail SMTP接続が不可の場合は、`MAIL_SUPPRESS_SEND = True` で送信をスキップし、コンソールにメール内容を出力するフォールバックを用意する

---

## ファイル一覧（追加分）

| ファイル | 内容 |
|---------|------|
| `check_deadlines.py` | 不成立判定バッチスクリプト |
| `utils/mail.py` | メール送信共通ヘルパー |
| `utils/payment.py` | 決済モック（成立/不成立/返金処理） |

---

*作成日：2026-03-17*
