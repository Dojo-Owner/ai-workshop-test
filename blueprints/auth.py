import re
import secrets
from datetime import timedelta
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db
from mail import send_mail

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


def _validate_password(password):
    """パスワード検証: 8文字以上、英字と数字を含む"""
    if len(password) < 8:
        return False
    if not re.search(r'[A-Za-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    return True


def _login_user(user_id, user_type):
    """セッションにログイン情報を保存する"""
    session.clear()
    session['user_id'] = user_id
    session['user_type'] = user_type
    session.permanent = True


# ===== 親ユーザー登録 =====

@auth_bp.route('/register/parent', methods=['GET', 'POST'])
def register_parent():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        name = request.form.get('name', '').strip()
        age_ranges = request.form.getlist('age_range')  # 子供の年齢帯（複数）

        # バリデーション
        error = None
        if not email or not password or not name:
            error = '全ての必須項目を入力してください。'
        elif not _validate_password(password):
            error = 'パスワードは8文字以上で、英字と数字を含む必要があります。'
        else:
            db = get_db()
            if db.execute('SELECT id FROM parent_users WHERE email = ?', (email,)).fetchone():
                error = 'このメールアドレスはすでに登録されています。'

        if error:
            flash(error, 'error')
            return render_template('auth/register_parent.html')

        # 登録処理
        token = secrets.token_urlsafe(32)
        db = get_db()
        db.execute(
            'INSERT INTO parent_users (email, password_hash, name, verification_token) VALUES (?, ?, ?, ?)',
            (email, generate_password_hash(password), name, token)
        )
        parent_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]

        # 子供の年齢帯を登録（空欄は除外）
        for ar in age_ranges:
            if ar:
                db.execute(
                    'INSERT INTO children (parent_user_id, age_range) VALUES (?, ?)',
                    (parent_id, ar)
                )
        db.commit()

        # 確認メール送信
        verify_url = url_for('auth.verify', token=token, _external=True)
        send_mail(
            email,
            '【貸切カンパ】メールアドレスの確認',
            f'以下のURLをクリックしてアカウントを有効化してください。\n\n{verify_url}\n\n'
            f'このメールに心当たりがない場合は無視してください。'
        )

        # 確認リンクをセッションに保存（開発用: 画面に表示するため）
        session['_dev_verify_url'] = verify_url
        return redirect(url_for('auth.verify_sent'))

    return render_template('auth/register_parent.html')


# ===== 飲食店オーナー登録 =====

@auth_bp.route('/register/owner', methods=['GET', 'POST'])
def register_owner():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()

        # バリデーション
        error = None
        if not email or not password or not name or not phone:
            error = '全ての必須項目を入力してください。'
        elif not _validate_password(password):
            error = 'パスワードは8文字以上で、英字と数字を含む必要があります。'
        else:
            db = get_db()
            if db.execute('SELECT id FROM owners WHERE email = ?', (email,)).fetchone():
                error = 'このメールアドレスはすでに登録されています。'

        if error:
            flash(error, 'error')
            return render_template('auth/register_owner.html')

        # 登録処理
        token = secrets.token_urlsafe(32)
        db = get_db()
        db.execute(
            'INSERT INTO owners (email, password_hash, name, phone, verification_token) VALUES (?, ?, ?, ?, ?)',
            (email, generate_password_hash(password), name, phone, token)
        )
        db.commit()

        # 確認メール送信
        verify_url = url_for('auth.verify', token=token, _external=True)
        send_mail(
            email,
            '【貸切カンパ】メールアドレスの確認',
            f'以下のURLをクリックしてアカウントを有効化してください。\n\n{verify_url}\n\n'
            f'このメールに心当たりがない場合は無視してください。'
        )

        session['_dev_verify_url'] = verify_url
        return redirect(url_for('auth.verify_sent'))

    return render_template('auth/register_owner.html')


# ===== メール認証 =====

@auth_bp.route('/verify/<token>')
def verify(token):
    db = get_db()

    # 親ユーザーのトークンを検索
    user = db.execute(
        'SELECT id FROM parent_users WHERE verification_token = ? AND is_verified = 0',
        (token,)
    ).fetchone()
    if user:
        db.execute(
            'UPDATE parent_users SET is_verified = 1, verification_token = NULL WHERE id = ?',
            (user['id'],)
        )
        db.commit()
        _login_user(user['id'], 'parent')
        flash('アカウントが有効化されました！ようこそ、貸切カンパへ。', 'success')
        return redirect(url_for('parent.index'))

    # 飲食店オーナーのトークンを検索
    owner = db.execute(
        'SELECT id FROM owners WHERE verification_token = ? AND is_verified = 0',
        (token,)
    ).fetchone()
    if owner:
        db.execute(
            'UPDATE owners SET is_verified = 1, verification_token = NULL WHERE id = ?',
            (owner['id'],)
        )
        db.commit()
        _login_user(owner['id'], 'owner')
        flash('アカウントが有効化されました！ようこそ、貸切カンパ管理画面へ。', 'success')
        return redirect(url_for('admin.index'))

    flash('無効または期限切れの認証リンクです。再度登録してください。', 'error')
    return redirect(url_for('auth.login'))


@auth_bp.route('/verify-sent')
def verify_sent():
    dev_verify_url = session.pop('_dev_verify_url', None)
    return render_template('auth/verify_sent.html', dev_verify_url=dev_verify_url)


# ===== ログイン・ログアウト =====

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        user_type = request.form.get('user_type', 'parent')

        db = get_db()
        error = None

        if user_type == 'parent':
            user = db.execute(
                'SELECT * FROM parent_users WHERE email = ?', (email,)
            ).fetchone()
            if user and check_password_hash(user['password_hash'], password):
                if not user['is_verified']:
                    error = 'メールアドレスの確認が完了していません。確認メールのリンクをクリックしてください。'
                else:
                    _login_user(user['id'], 'parent')
                    next_url = request.args.get('next')
                    return redirect(next_url or url_for('parent.index'))
            else:
                error = 'メールアドレスまたはパスワードが正しくありません。'

        else:  # owner
            owner = db.execute(
                'SELECT * FROM owners WHERE email = ?', (email,)
            ).fetchone()
            if owner and check_password_hash(owner['password_hash'], password):
                if not owner['is_verified']:
                    error = 'メールアドレスの確認が完了していません。確認メールのリンクをクリックしてください。'
                else:
                    _login_user(owner['id'], 'owner')
                    return redirect(url_for('admin.index'))
            else:
                error = 'メールアドレスまたはパスワードが正しくありません。'

        flash(error, 'error')
        return render_template('auth/login.html', user_type=user_type)

    return render_template('auth/login.html', user_type='parent')


@auth_bp.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user_type', None)
    session.modified = True
    return redirect(url_for('parent.index'))
