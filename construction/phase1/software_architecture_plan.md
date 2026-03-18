# ソフトウェアアーキテクチャ設計計画：Phase 1（MVP）

## 対象

`inception/` 配下の以下ファイルを参照し、Phase 1（MVP）の16ストーリーを実装するためのソフトウェア設計を行う。

- `inception/user_stories.md` — ユーザーストーリー・受け入れ基準
- `inception/epics_definition.md` — エピック定義・KPI
- `inception/prioritization_and_mvp.md` — MVP定義・フェーズ計画

---

## ステップ

- [x] **ステップ1: 技術スタック・基盤の選定**

  MVP実装に使用する技術スタックを決定する。以下の選定は設計全体に影響するため、最初に確定させる。

  [Question] フロントエンドのフレームワークは何を想定していますか？（例：Next.js / Nuxt.js / React SPA / Vue SPA / その他）
  [Answer] Flask テンプレート（Jinja2）によるサーバーサイドレンダリング。SPAフレームワークは使用しない。（既存プロジェクト `ai-workshop-test-main` の構成に準拠）

  [Question] バックエンドのフレームワーク・言語は何を想定していますか？（例：Node.js + Express / NestJS / Ruby on Rails / Django / Go / その他）
  [Answer] Python + Flask（既存プロジェクト `ai-workshop-test-main` の構成に準拠）

  [Question] データベースは何を想定していますか？（例：PostgreSQL / MySQL / その他）
  [Answer] SQLite（既存プロジェクト `ai-workshop-test-main` の構成に準拠）

  [Question] ホスティング・インフラはどこを想定していますか？（例：AWS / GCP / Vercel + Supabase / Render / Heroku / その他）
  [Answer] GitHub Codespaces（既存プロジェクト `ai-workshop-test-main` の構成に準拠。ワークショップ用途のため本番運用環境は対象外）

  [Question] 認証の仕組みはどうしますか？（例：自前実装（JWT） / Firebase Authentication / Auth0 / Supabase Auth / その他）
  [Answer] Flask のセッション機能（`flask.session`）を使った自前実装。パスワードは `werkzeug.security` でハッシュ化。（既存構成のシンプルさに合わせる）

  [Question] メール送信サービスはどれを想定していますか？（例：SendGrid / Amazon SES / Resend / Mailgun / その他）
  [Answer] Flaskの flask-mail + GmailのSMTP

  [Question] 決済はStripeを想定していますが、Stripe Connectを利用して飲食店への直接分配を行いますか？それともプラットフォームアカウントで一旦受けて手動入金する形ですか？
  [Answer] ワークショップ用途なので実際の決済は行わず、動きだけそれっぽく作る形にします。

  出力ファイル：`construction/phase1/docs/01_tech_stack.md`

---

- [x] **ステップ2: データモデル設計**

  MVP対象の全エンティティ（ユーザー・店舗・カンパ枠・エントリー・決済 等）のER図と各テーブル定義を設計する。

  [Question] 親ユーザーが登録する「子供の年齢帯」は選択肢制（0〜2歳/3〜5歳/6〜8歳/9〜11歳 等のレンジ）ですか？それとも具体的な年齢（数値入力）ですか？
  [Answer] 0〜2歳/3〜5歳/6〜8歳/9〜11歳 等のレンジ。

  [Question] 1つの飲食店アカウントは1店舗のみ管理する想定ですか？それとも複数店舗を管理できるようにしますか？
  [Answer] 1つの飲食店アカウントで複数の店舗を管理できるようにします。

  [Question] カンパ枠の料金は「1組あたり」の固定金額ですか？大人人数・子供人数によって変動しますか？
  [Answer] 大人人数・子供人数によって変動します。基本コース料金になる前提で、大人コースXXX円、子供コースYYY円と決まっています。
  例えば、カンパ枠として仮に2テーブル(Aテーブル:~3名、Bテーブル:~4名)あったとしたら、Aテーブル組(大人２名、子供１名）の場合大人コースX２、子供コースx１の料金が発生する形です。

  出力ファイル：`construction/phase1/docs/02_data_model.md`

---

- [x] **ステップ3: ルーティング設計**

  Flask のルート（URL）一覧を設計する。サーバーサイドレンダリング構成のため、各ルートのHTTPメソッド・パス・処理概要・認証要件・対応するテンプレートを定義する。親ユーザー向け（`/`）と飲食店管理画面（`/admin/`）を Blueprint で分離する。

  出力ファイル：`construction/phase1/docs/03_routing_design.md`

---

- [x] **ステップ4: 画面一覧・画面遷移設計**

  親ユーザー（SPブラウザ）と飲食店オーナー（PCブラウザ）それぞれの画面一覧、各画面に含まれる要素、画面間の遷移フローを設計する。

  [Question] 親ユーザーと飲食店オーナーのアプリケーションは同一ドメインで運用しますか？それとも別ドメイン（例：app.example.com と admin.example.com）にしますか？
  [Answer] 同一Flaskアプリ内でルートプレフィックスにより分離（例：`/` 以下 = 親ユーザー向け、`/admin/` 以下 = 飲食店管理画面）。Flaskの Blueprint で分割管理する。（既存構成が単一アプリケーションのため）

  出力ファイル：`construction/phase1/docs/04_screen_design.md`

---

- [x] **ステップ5: 決済フロー設計**

  Stripe連携のフロー詳細を設計する。仮決済（オーソリ）→ 成立時キャプチャ → 不成立時オーソリ解除 → 成立後キャンセル時の返金処理をシーケンス図で定義する。

  [Question] キャンセルポリシーの具体的な返金率を確認します。以下の想定で正しいですか？それとも別のルールがありますか？
  - 開催日の4日前以前のキャンセル → 全額返金
  - 開催日の3日前〜前日のキャンセル → 50%返金
  - 当日キャンセル → 返金なし
  [Answer] 前日キャンセルで５０％返金、当日キャンセルで返金無し、それ以外は全額返金。

  [Question] プラットフォーム手数料（10〜15%）はMVP段階ではいくらに固定しますか？
  [Answer] １０％で。

  出力ファイル：`construction/phase1/docs/05_payment_flow.md`

---

- [x] **ステップ6: メール通知設計**

  送信するメール通知の一覧・送信トリガー・件名・本文テンプレート構成・宛先を設計する。

  [Question] メールの差出人アドレスとサービス名は決まっていますか？（例：noreply@kashikiri-kampa.jp / 「貸切カンパ」）
  [Answer] noreply@kashikiri-kampa.comで。

  出力ファイル：`construction/phase1/docs/06_notification_design.md`

---

- [x] **ステップ7: バッチ処理・非同期処理設計**

  カンパ成立/不成立の自動判定（成立期限到来時の処理）、オーソリ解除・キャプチャの自動実行、メール送信キューの仕組みを設計する。

  出力ファイル：`construction/phase1/docs/07_batch_async_design.md`

---

- [x] **ステップ8: セキュリティ設計**

  認証・認可、パスワードハッシュ化、CSRF/XSS対策、決済データの取り扱い、レート制限、CORS設定などのセキュリティ要件を設計する。

  出力ファイル：`construction/phase1/docs/08_security_design.md`

---

- [x] **ステップ9: インフラ・デプロイ設計**

  ステップ1で確定したインフラ上での環境構成（開発・ステージング・本番）、CI/CD、ログ・監視の設計を行う。

  出力ファイル：`construction/phase1/docs/09_infra_deploy.md`

---

## 成果物一覧

| # | ファイル | 内容 |
|---|---------|------|
| 1 | `construction/phase1/docs/01_tech_stack.md` | 技術スタック・採用根拠 |
| 2 | `construction/phase1/docs/02_data_model.md` | ER図・テーブル定義 |
| 3 | `construction/phase1/docs/03_routing_design.md` | ルーティング一覧・処理概要 |
| 4 | `construction/phase1/docs/04_screen_design.md` | 画面一覧・画面遷移図 |
| 5 | `construction/phase1/docs/05_payment_flow.md` | Stripe決済フロー・シーケンス図 |
| 6 | `construction/phase1/docs/06_notification_design.md` | メール通知一覧・テンプレート構成 |
| 7 | `construction/phase1/docs/07_batch_async_design.md` | バッチ・非同期処理設計 |
| 8 | `construction/phase1/docs/08_security_design.md` | セキュリティ要件 |
| 9 | `construction/phase1/docs/09_infra_deploy.md` | インフラ・デプロイ構成 |

---

*作成日：2026-03-17*  
*ステータス：全ステップ完了 ✅*
