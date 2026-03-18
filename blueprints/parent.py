from flask import Blueprint, render_template, redirect, url_for, session
from db import get_db

parent_bp = Blueprint('parent', __name__)

AGE_RANGE_LABELS = {
    '0-2': '0〜2歳',
    '3-5': '3〜5歳',
    '6-8': '6〜8歳',
    '9-11': '9〜11歳',
}


# ===== カンパ枠一覧（E1で本実装） =====

@parent_bp.route('/')
def index():
    return render_template('parent/index.html')


# ===== マイページ =====

@parent_bp.route('/mypage')
def mypage():
    if not session.get('user_id') or session.get('user_type') != 'parent':
        return redirect(url_for('auth.login'))
    db = get_db()
    user = db.execute(
        'SELECT * FROM parent_users WHERE id = ?', (session['user_id'],)
    ).fetchone()
    children = db.execute(
        'SELECT * FROM children WHERE parent_user_id = ?', (session['user_id'],)
    ).fetchall()
    return render_template('parent/mypage.html', user=user, children=children,
                           age_range_labels=AGE_RANGE_LABELS)
