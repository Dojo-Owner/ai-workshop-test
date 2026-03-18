import sqlite3
from flask import g, current_app


def get_db():
    """リクエスト中で使いまわせるDB接続を返す"""
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row  # カラム名でアクセスできるようにする
        g.db.execute('PRAGMA foreign_keys = ON')
    return g.db


def close_db(e=None):
    """リクエスト終了時にDB接続を閉じる"""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_app(app):
    """アプリにDB管理を登録する"""
    app.teardown_appcontext(close_db)
