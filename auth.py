"""
TelcoInsight - Authentication Routes
Mengelola login, register, dan logout pengguna
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from models.user import User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Halaman login pengguna"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)

        if not username or not password:
            flash('Username dan password wajib diisi.', 'danger')
            return render_template('login.html')

        from flask import current_app
        db_path = current_app.config['DATABASE_PATH']
        user = User.get_by_username(username, db_path)

        if user and user.check_password(password):
            login_user(user, remember=bool(remember))
            flash(f'Selamat datang, {user.username}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.index'))
        else:
            flash('Username atau password salah.', 'danger')

    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Halaman registrasi pengguna baru"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validasi input
        if not all([username, email, password, confirm_password]):
            flash('Semua field wajib diisi.', 'danger')
            return render_template('register.html')

        if len(username) < 3:
            flash('Username minimal 3 karakter.', 'danger')
            return render_template('register.html')

        if password != confirm_password:
            flash('Password dan konfirmasi password tidak cocok.', 'danger')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password minimal 6 karakter.', 'danger')
            return render_template('register.html')

        from flask import current_app
        db_path = current_app.config['DATABASE_PATH']

        # Cek apakah username sudah ada
        existing = User.get_by_username(username, db_path)
        if existing:
            flash('Username sudah digunakan. Silakan pilih username lain.', 'danger')
            return render_template('register.html')

        # Buat user baru
        new_user = User.create(username, email, password, db_path)
        if new_user:
            flash('Registrasi berhasil! Silakan login.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Terjadi kesalahan saat registrasi. Coba lagi.', 'danger')

    return render_template('register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """Logout pengguna"""
    logout_user()
    session.clear()
    flash('Anda telah berhasil logout.', 'info')
    return redirect(url_for('auth.login'))
