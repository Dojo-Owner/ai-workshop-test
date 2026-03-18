# 決済フロー設計：Phase 1（MVP）

## 概要

ワークショップ用途のため、実際のStripe連携は行わない。決済のUIと状態遷移をモックで再現し、仮決済→成立→確定 / 不成立→解除のフローを体験できるようにする。

---

## モック決済の方針

- カード入力フォームは表示するが、**実際のカード情報は送信しない**
- フォーム送信時に「成功」を返すダミー処理を実行し、`payments` テーブルのステータスを遷移させる
- ユーザーから見た体験は本物の決済フローと同等にする

---

## 決済ステータス遷移図

```
                       エントリー時
                           │
                           ▼
                     ┌──────────┐
                     │ authorized │  仮決済（オーソリ）
                     └──────┬───┘
                            │
              ┌─────────────┼─────────────┐
              │             │             │
         カンパ成立    カンパ不成立    飲食店取り消し
              │             │             │
              ▼             ▼             ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │ captured  │  │  voided   │  │  voided   │
        │ 決済確定   │  │ オーソリ解除│  │ オーソリ解除│
        └──────┬───┘  └──────────┘  └──────────┘
               │
          ユーザーキャンセル
               │
    ┌──────────┼──────────┐
    │          │          │
  2日前以前   前日      当日
    │          │          │
    ▼          ▼          ▼
┌────────┐┌────────┐┌────────┐
│refunded ││refunded ││no      │
│_full    ││_partial ││_refund │
│全額返金  ││50%返金  ││返金なし │
└────────┘└────────┘└────────┘
```

---

## フロー詳細

### 1. エントリー（仮決済）

**トリガー**: 親ユーザーがエントリーフォームを送信

**処理手順**:
1. カード入力バリデーション（フォーマットチェックのみ。実際の与信は行わない）
2. `entries` レコードを `status = 'pending'` で作成
3. `payments` レコードを `status = 'authorized'` で作成
4. 金額計算: `total_amount = (adult_price × adult_count) + (child_price × child_count)`
5. 手数料計算: `platform_fee = total_amount × 0.10`（切り捨て）
6. 店舗入金額計算: `restaurant_amount = total_amount - platform_fee`
7. エントリー確認メール送信

### 2. カンパ成立（決済確定）

**トリガー**: エントリー数が `min_groups` に到達した時

**処理手順**:
1. `kampa_slots.status` を `open` → `fulfilled` に更新
2. 全エントリーの `entries.status` を `pending` → `confirmed` に更新
3. 全決済の `payments.status` を `authorized` → `captured` に更新
4. 親ユーザーへ成立通知メール送信（全員分）
5. 飲食店オーナーへ成立通知メール送信

**成立判定のタイミング**:
- **即時判定**: エントリー処理の最後に「現在のエントリー数 ≥ min_groups」をチェック。達していれば即座に成立処理を実行
- 成立期限は「期限内に達しなかった場合の不成立判定」に使用する

### 3. カンパ不成立（オーソリ解除）

**トリガー**: 成立期限を過ぎた時点で `min_groups` に未達

**処理手順**:
1. `kampa_slots.status` を `open` → `expired` に更新
2. 全エントリーの `entries.status` を `pending` → `cancelled_expired` に更新
3. 全決済の `payments.status` を `authorized` → `voided` に更新
4. 親ユーザーへ不成立通知メール送信（全員分）
5. 飲食店オーナーへ不成立通知メール送信

### 4. 成立後のキャンセル（返金）

**トリガー**: 親ユーザーがキャンセル申請

**処理手順**:
1. キャンセル可否判定（`entries.status` が `confirmed` であること）
2. 返金額の計算（下記ポリシーに基づく）
3. `entries.status` を `confirmed` → `cancelled_by_user` に更新
4. `payments.status` を返金結果に応じて更新
5. 飲食店オーナーへキャンセル通知メール送信

---

## キャンセルポリシー

| 条件 | 返金率 | payments.status | 返金額の計算 |
|------|--------|----------------|------------|
| 開催日の前日より前にキャンセル | **100%** | `refunded_full` | total_amount 全額 |
| 開催日の**前日**にキャンセル | **50%** | `refunded_partial` | total_amount × 0.50（切り捨て） |
| 開催日の**当日**にキャンセル | **0%** | `no_refund` | 0円 |

### 「前日」の判定ロジック

```python
from datetime import date, timedelta

event_date = kampa_slot.event_date  # 開催日
cancel_date = date.today()          # キャンセル申請日

if cancel_date < event_date - timedelta(days=1):
    # 前日より前 → 全額返金
    refund_rate = 1.0
    payment_status = 'refunded_full'
elif cancel_date == event_date - timedelta(days=1):
    # 前日 → 50%返金
    refund_rate = 0.5
    payment_status = 'refunded_partial'
else:
    # 当日以降 → 返金なし
    refund_rate = 0.0
    payment_status = 'no_refund'

refund_amount = int(total_amount * refund_rate)
```

---

## プラットフォーム手数料

| 項目 | 値 |
|------|------|
| 手数料率 | **10%**（固定） |
| 計算方法 | `platform_fee = int(total_amount * 0.10)` |
| 店舗入金額 | `restaurant_amount = total_amount - platform_fee` |

### 金額計算例

| 項目 | 計算 | 金額 |
|------|------|------|
| 大人2名 × ¥3,500 | 2 × 3,500 | ¥7,000 |
| 子供1名 × ¥1,500 | 1 × 1,500 | ¥1,500 |
| **合計（total_amount）** | | **¥8,500** |
| プラットフォーム手数料（10%） | 8,500 × 0.10 | ¥850 |
| 店舗入金額 | 8,500 - 850 | ¥7,650 |

---

## モック実装の `utils/payment.py`（設計）

```python
def authorize_payment(entry_id, amount):
    """仮決済（オーソリ）モック"""
    # payments テーブルに status='authorized' で INSERT
    # 実際のカード与信は行わない

def capture_payments(kampa_slot_id):
    """成立時の一括決済確定モック"""
    # 該当枠の全 payments を status='captured' に UPDATE

def void_payments(kampa_slot_id):
    """不成立時の一括オーソリ解除モック"""
    # 該当枠の全 payments を status='voided' に UPDATE

def refund_payment(entry_id, refund_rate):
    """キャンセル時の返金モック"""
    # refund_rate に応じて payments.status を更新
```

---

*作成日：2026-03-17*
