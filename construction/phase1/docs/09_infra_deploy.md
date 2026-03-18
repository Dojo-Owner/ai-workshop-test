# インフラ・デプロイ設計：Phase 1（MVP）

## 概要

ワークショップ用途のため、GitHub Codespaces をそのまま開発・実行環境として使用する。本番運用向けのインフラ設計は対象外とする。

---

## 環境構成

| 環境 | 用途 | プラットフォーム |
|------|------|---------------|
| 開発・実行 | ワークショップ中の開発・動作確認 | GitHub Codespaces |

ステージング・本番環境は設けない。

---

## GitHub Codespaces の構成

### ベースイメージ

デフォルトの Codespaces イメージ（Python 3.12+ プリインストール済み）

### 起動時の自動セットアップ

`.devcontainer/devcontainer.json` または Codespace 起動後のスクリプト（`.devcontainer/post-create.sh`）で以下を自動実行：

```bash
pip install -r requirements.txt
python init_db.py
echo "✅ セットアップ完了！"
```

### アプリケーション起動

```bash
python app.py
```

Flask の開発サーバーが `0.0.0.0:5000` で起動。Codespaces がポートフォワーディングを自動で行い、ブラウザからアクセス可能になる。

---

## ファイル構成（最終形）

```
ai-workshop-test-main/
├── .devcontainer/
│   └── devcontainer.json         # Codespaces 設定
├── .env.example                  # 環境変数テンプレート
├── .gitignore                    # .env, kampa.db, __pycache__ 等
├── CLAUDE.md                     # Claude Code 用プロジェクト説明
├── README.md                     # ワークショップ手順
├── app.py                        # Flask アプリケーションエントリーポイント
├── config.py                     # 設定（メール・セッション等）
├── init_db.py                    # DB 初期化スクリプト
├── check_deadlines.py            # 不成立判定バッチ
├── seed_data.py                  # デモ用初期データ投入スクリプト
├── models.py                     # DB ヘルパー関数
├── requirements.txt              # 依存パッケージ
├── kampa.db                      # SQLite データベースファイル（自動生成）
├── blueprints/
│   ├── __init__.py
│   ├── auth.py                   # 認証 Blueprint
│   ├── parent.py                 # 親ユーザー向け Blueprint
│   └── admin.py                  # 飲食店管理画面 Blueprint
├── utils/
│   ├── __init__.py
│   ├── mail.py                   # メール送信ヘルパー
│   ├── payment.py                # 決済モック
│   └── decorators.py             # 認証・認可デコレータ
├── templates/
│   ├── base.html                 # 共通レイアウト
│   ├── auth/
│   │   ├── register_parent.html
│   │   ├── register_owner.html
│   │   ├── verify_sent.html
│   │   └── login.html
│   ├── parent/
│   │   ├── index.html
│   │   ├── slot_detail.html
│   │   ├── entry_form.html
│   │   ├── entry_complete.html
│   │   ├── reservation.html
│   │   ├── cancel_complete.html
│   │   └── mypage.html
│   ├── admin/
│   │   ├── index.html
│   │   ├── restaurant_form.html
│   │   ├── restaurant_detail.html
│   │   ├── restaurant_edit.html
│   │   ├── slot_form.html
│   │   └── slot_detail.html
│   └── emails/
│       ├── verify_parent.html
│       ├── verify_owner.html
│       ├── entry_complete.html
│       ├── fulfilled_parent.html
│       ├── fulfilled_owner.html
│       ├── expired_parent.html
│       ├── expired_owner.html
│       ├── cancel_parent.html
│       ├── cancel_owner.html
│       └── slot_cancelled_parent.html
└── static/
    └── style.css                 # スタイルシート
```

---

## デモ用初期データ

`seed_data.py` で以下のデモデータを投入する：

| テーブル | データ内容 |
|---------|----------|
| owners | デモ飲食店オーナー 2件 |
| restaurants | デモ店舗 3件（インフラ情報入り） |
| parent_users | デモ親ユーザー 3件 |
| children | デモ子供情報 5件 |
| kampa_slots | デモカンパ枠 5件（各種ステータス） |
| entries | デモエントリー 数件 |

```bash
python seed_data.py
```

---

## .gitignore

```
.env
kampa.db
__pycache__/
*.pyc
.DS_Store
```

---

## .env.example

```
SECRET_KEY=your-secret-key-here-change-this
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=noreply@kashikiri-kampa.com
```

---

## ログ・監視

ワークショップ用途のため、ログ・監視は最小限とする。

| 項目 | 仕様 |
|------|------|
| アプリケーションログ | Flask の `debug=True` によるコンソール出力 |
| エラー表示 | Flask デバッグモードのスタックトレース表示 |
| メール送信ログ | 送信成功/失敗をコンソールに出力 |
| バッチ実行ログ | `check_deadlines.py` の処理件数をコンソールに出力 |

---

*作成日：2026-03-17*
