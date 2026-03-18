from flask import Blueprint, render_template, redirect, url_for, session
from db import get_db

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


# ===== 管理画面トップ（E6で本実装） =====

@admin_bp.route('/')
def index():
    if not session.get('user_id') or session.get('user_type') != 'owner':
        return redirect(url_for('auth.login'))
    db = get_db()
    owner = db.execute(
        'SELECT * FROM owners WHERE id = ?', (session['user_id'],)
    ).fetchone()
    return render_template('admin/index.html', owner=owner)
