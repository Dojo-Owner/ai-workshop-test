import sqlite3

db = sqlite3.connect("kampa.db")

# オーナー（飲食店アカウント）
db.execute("""
    CREATE TABLE IF NOT EXISTS owners (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        is_verified INTEGER DEFAULT 0,
        verification_token TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

# 店舗
db.execute("""
    CREATE TABLE IF NOT EXISTS restaurants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        address TEXT NOT NULL,
        area TEXT,
        description TEXT,
        stroller_ok INTEGER DEFAULT -1,
        private_room INTEGER DEFAULT -1,
        nursing_room INTEGER DEFAULT -1,
        diaper_changing INTEGER DEFAULT -1,
        elevator INTEGER DEFAULT -1,
        floor INTEGER,
        kids_chair INTEGER DEFAULT -1,
        kids_tableware INTEGER DEFAULT -1,
        allergy_support INTEGER DEFAULT -1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (owner_id) REFERENCES owners(id)
    )
""")

# カンパ枠
db.execute("""
    CREATE TABLE IF NOT EXISTS kampa_slots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        restaurant_id INTEGER NOT NULL,
        event_date DATE NOT NULL,
        start_time TIME NOT NULL,
        end_time TIME NOT NULL,
        max_groups INTEGER NOT NULL,
        min_groups INTEGER NOT NULL CHECK(min_groups >= 2 AND min_groups <= 10),
        deadline DATETIME NOT NULL,
        course_name TEXT NOT NULL,
        course_description TEXT NOT NULL,
        adult_price INTEGER NOT NULL,
        child_price INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'open',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
    )
""")

# 親ユーザー
db.execute("""
    CREATE TABLE IF NOT EXISTS parent_users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        name TEXT NOT NULL,
        is_verified INTEGER DEFAULT 0,
        verification_token TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

# 子供情報
db.execute("""
    CREATE TABLE IF NOT EXISTS children (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        parent_user_id INTEGER NOT NULL,
        age_range TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (parent_user_id) REFERENCES parent_users(id)
    )
""")

# エントリー
db.execute("""
    CREATE TABLE IF NOT EXISTS entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kampa_slot_id INTEGER NOT NULL,
        parent_user_id INTEGER NOT NULL,
        adult_count INTEGER NOT NULL,
        child_count INTEGER NOT NULL,
        total_amount INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        policy_agreed INTEGER NOT NULL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (kampa_slot_id) REFERENCES kampa_slots(id),
        FOREIGN KEY (parent_user_id) REFERENCES parent_users(id),
        UNIQUE(kampa_slot_id, parent_user_id)
    )
""")

# 決済（モック）
db.execute("""
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        entry_id INTEGER NOT NULL UNIQUE,
        amount INTEGER NOT NULL,
        platform_fee INTEGER NOT NULL,
        restaurant_amount INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'authorized',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (entry_id) REFERENCES entries(id)
    )
""")

db.commit()
db.close()
print("データベース初期化完了！（kampa.db）")
