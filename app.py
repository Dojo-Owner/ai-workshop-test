import os
from datetime import timedelta
from flask import Flask
from db import init_app as init_db_app

app = Flask(__name__)

# 設定
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['DATABASE'] = 'kampa.db'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

# DB管理を登録
init_db_app(app)

# Blueprint を登録
from blueprints.auth import auth_bp
from blueprints.parent import parent_bp
from blueprints.admin import admin_bp

app.register_blueprint(auth_bp)
app.register_blueprint(parent_bp)
app.register_blueprint(admin_bp)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
