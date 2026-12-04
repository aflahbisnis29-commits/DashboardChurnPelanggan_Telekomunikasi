"""
TelcoInsight - Configuration Module
Menyimpan semua konfigurasi aplikasi Flask
"""

import os
from datetime import timedelta

# Direktori dasar proyek
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Render otomatis mengisi variabel lingkungan RENDER=true di server mereka
IS_PRODUCTION = bool(os.environ.get('RENDER'))


def _get_secret_key():
    """Ambil SECRET_KEY dari environment. Di production wajib diisi."""
    key = os.environ.get('SECRET_KEY')
    if key:
        return key
    if IS_PRODUCTION:
        raise RuntimeError(
            "SECRET_KEY belum diatur. Tambahkan di Render > Environment Variables."
        )
    # Hanya untuk development lokal
    return 'telcoinsight-dev-only-key'


class Config:
    """Konfigurasi utama aplikasi Flask"""

    # Secret key untuk session management
    SECRET_KEY = _get_secret_key()

    # Konfigurasi database SQLite
    DATABASE_PATH = os.environ.get('DATABASE_PATH') or os.path.join(BASE_DIR, 'database.db')
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi upload file
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'data', 'raw')
    PROCESSED_FOLDER = os.path.join(BASE_DIR, 'data', 'processed')
    ALLOWED_EXTENSIONS = {'csv'}

    # Batas upload (MB). Di Render free (RAM 512 MB) dibatasi lebih kecil.
    _default_upload_mb = 10 if IS_PRODUCTION else 50
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_UPLOAD_MB', _default_upload_mb)) * 1024 * 1024

    # Konfigurasi session
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    # Otomatis True di Render (HTTPS), bisa dioverride lewat environment variable
    SESSION_COOKIE_SECURE = os.environ.get(
        'SESSION_COOKIE_SECURE', 'True' if IS_PRODUCTION else 'False'
    ).lower() == 'true'
    SEND_FILE_MAX_AGE_DEFAULT = 0

    # Dataset default
    DEFAULT_DATASET = os.path.join(BASE_DIR, 'data', 'raw', 'telco_churn.csv')

    # Konfigurasi export
    EXPORT_FOLDER = os.path.join(BASE_DIR, 'data', 'processed')

    # Kolom wajib dalam dataset
    REQUIRED_COLUMNS = [
        'customerID', 'gender', 'SeniorCitizen', 'Partner', 'Dependents',
        'tenure', 'PhoneService', 'MultipleLines', 'InternetService',
        'OnlineSecurity', 'OnlineBackup', 'DeviceProtection', 'TechSupport',
        'StreamingTV', 'StreamingMovies', 'Contract', 'PaperlessBilling',
        'PaymentMethod', 'MonthlyCharges', 'TotalCharges', 'Churn'
    ]

    # Segmentasi tenure
    TENURE_SEGMENTS = {
        'New Customer': (0, 12),
        'Medium Customer': (13, 36),
        'Loyal Customer': (37, 999)
    }

    # Warna tema (DropX Admin Indigo/Slate)
    THEME_COLORS = {
        'primary': '#6366f1',
        'secondary': '#8b5cf6',
        'success': '#10b981',
        'warning': '#f59e0b',
        'danger': '#ef4444',
        'light': '#f9fafb',
        'dark': '#0f172a'
    }


# Pastikan folder data ada (git tidak menyimpan folder kosong)
for _folder in (Config.UPLOAD_FOLDER, Config.PROCESSED_FOLDER, Config.EXPORT_FOLDER):
    os.makedirs(_folder, exist_ok=True)
