"""
TelcoInsight - User Model
Model pengguna menggunakan SQLite langsung (tanpa ORM eksternal)
"""

import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin


class User(UserMixin):
    """Model pengguna untuk Flask-Login"""

    def __init__(self, id, username, email, password_hash):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def check_password(self, password):
        """Verifikasi password"""
        return check_password_hash(self.password_hash, password)

    @staticmethod
    def get_by_id(user_id, db_path):
        """Mengambil user berdasarkan ID"""
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return User(row['id'], row['username'], row['email'], row['password_hash'])
        return None

    @staticmethod
    def get_by_username(username, db_path):
        """Mengambil user berdasarkan username"""
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return User(row['id'], row['username'], row['email'], row['password_hash'])
        return None

    @staticmethod
    def get_by_email(email, db_path):
        """Mengambil user berdasarkan email"""
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return User(row['id'], row['username'], row['email'], row['password_hash'])
        return None

    @staticmethod
    def create(username, email, password, db_path):
        """Membuat user baru"""
        password_hash = generate_password_hash(password)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                (username, email, password_hash)
            )
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return User(user_id, username, email, password_hash)
        except sqlite3.IntegrityError:
            conn.close()
            return None


def init_database(db_path):
    """Inisialisasi tabel database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Buat tabel users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Buat tabel dataset_sessions untuk menyimpan info upload
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dataset_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            filename TEXT NOT NULL,
            filepath TEXT NOT NULL,
            row_count INTEGER,
            col_count INTEGER,
            upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    conn.commit()

    # Buat akun demo jika belum ada
    cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ('demo',))
    if cursor.fetchone()[0] == 0:
        from werkzeug.security import generate_password_hash
        demo_hash = generate_password_hash('demo123')
        cursor.execute(
            'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
            ('demo', 'demo@telcoinsight.com', demo_hash)
        )
        conn.commit()

    conn.close()
