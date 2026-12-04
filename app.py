"""
TelcoInsight - Customer Churn Analytics Dashboard
Aplikasi Flask utama - Entry Point
"""

from flask import Flask, redirect, url_for
from flask_login import LoginManager
from config import Config
from models.user import User, init_database
import os


def create_app():
    """Factory function untuk membuat aplikasi Flask"""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Pastikan folder yang diperlukan ada
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['PROCESSED_FOLDER'], exist_ok=True)

    # Inisialisasi database SQLite
    init_database(app.config['DATABASE_PATH'])

    # Setup Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Silakan login untuk mengakses halaman ini.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        """Callback untuk memuat user dari session"""
        return User.get_by_id(int(user_id), app.config['DATABASE_PATH'])

    # Daftarkan semua Blueprint (routes)
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.analysis import analysis_bp
    from routes.data_management import data_mgmt_bp
    from routes.export import export_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(data_mgmt_bp)
    app.register_blueprint(export_bp)

    # Route root redirect ke dashboard atau login
    @app.route('/')
    def root():
        return redirect(url_for('dashboard.index'))

    # Error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        from flask import render_template
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_error(e):
        from flask import render_template
        return render_template('500.html'), 500

    return app


# Instance aplikasi untuk WSGI / Gunicorn (gunicorn app:app)
app = create_app()

# Jalankan aplikasi secara lokal
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '127.0.0.1')
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    print("=" * 60)
    print("  TelcoInsight - Customer Churn Analytics Dashboard")
    print("=" * 60)
    print(f"  Aplikasi berjalan di: http://{host}:{port}")
    print("  Akun demo  : username=demo | password=demo123")
    print("  Tekan Ctrl+C untuk menghentikan server")
    print("=" * 60)
    app.run(debug=debug, host=host, port=port)
