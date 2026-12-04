"""
TelcoInsight - Data Management Routes
Upload, preview, cleaning, dan download dataset
"""

import os
import json
from datetime import datetime
from flask import (
    Blueprint, render_template, request, session,
    jsonify, redirect, url_for, flash, current_app, send_file
)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from services.data_loader import load_dataset, validate_dataset, get_dataset_info
from services.data_cleaning import (
    clean_dataset, get_missing_value_report, get_duplicate_report
)

data_mgmt_bp = Blueprint('data_management', __name__)


def allowed_file(filename):
    """Periksa apakah file memiliki ekstensi yang diizinkan"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


@data_mgmt_bp.route('/data-management')
@login_required
def data_management():
    """Halaman manajemen data"""
    df = None
    dataset_path = session.get('dataset_path', current_app.config['DEFAULT_DATASET'])

    if dataset_path and os.path.exists(dataset_path):
        df = load_dataset(dataset_path)

    dataset_info = get_dataset_info(df) if df is not None else {}
    missing_report = get_missing_value_report(df) if df is not None else []
    dup_report = get_duplicate_report(df) if df is not None else {}

    # Preview 10 baris pertama
    preview_data = None
    preview_columns = []
    if df is not None:
        preview_data = df.head(10).to_dict(orient='records')
        preview_columns = df.columns.tolist()

    dataset_name = session.get('dataset_name', 'Telco Customer Churn (Default)')

    return render_template(
        'data_management.html',
        dataset_info=dataset_info,
        missing_report=missing_report,
        dup_report=dup_report,
        preview_data=preview_data,
        preview_columns=preview_columns,
        active_page='data_management',
        dataset_name=dataset_name,
        dataset_path=dataset_path
    )


@data_mgmt_bp.route('/upload', methods=['POST'])
@login_required
def upload_dataset():
    """Upload dataset CSV baru"""
    if 'file' not in request.files:
        flash('Tidak ada file yang dipilih.', 'danger')
        return redirect(url_for('data_management.data_management'))

    file = request.files['file']

    if file.filename == '':
        flash('Tidak ada file yang dipilih.', 'danger')
        return redirect(url_for('data_management.data_management'))

    if not allowed_file(file.filename):
        flash('Format file tidak diizinkan. Hanya file CSV yang diterima.', 'danger')
        return redirect(url_for('data_management.data_management'))

    # Simpan file dengan nama yang aman
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    new_filename = f"{timestamp}_{filename}"
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], new_filename)

    try:
        file.save(filepath)
    except Exception as e:
        flash(f'Gagal menyimpan file: {str(e)}', 'danger')
        return redirect(url_for('data_management.data_management'))

    # Validasi dataset
    df = load_dataset(filepath)
    if df is None:
        os.remove(filepath)
        flash('File tidak dapat dibaca sebagai CSV yang valid.', 'danger')
        return redirect(url_for('data_management.data_management'))

    validation = validate_dataset(df)
    if not validation['valid']:
        os.remove(filepath)
        flash(f"Validasi gagal: {validation['message']}", 'danger')
        return redirect(url_for('data_management.data_management'))

    # Simpan info ke session
    session['dataset_path'] = filepath
    session['dataset_name'] = filename
    session['dataset_rows'] = len(df)
    session['dataset_cols'] = len(df.columns)

    flash(
        f'Dataset "{filename}" berhasil diunggah! '
        f'({len(df):,} baris, {len(df.columns)} kolom)',
        'success'
    )
    return redirect(url_for('data_management.data_management'))


@data_mgmt_bp.route('/clean-dataset', methods=['POST'])
@login_required
def clean_dataset_route():
    """Proses cleaning dataset dan simpan hasilnya"""
    dataset_path = session.get('dataset_path', current_app.config['DEFAULT_DATASET'])

    if not dataset_path or not os.path.exists(dataset_path):
        return jsonify({'error': 'Dataset tidak ditemukan'}), 404

    df = load_dataset(dataset_path)
    if df is None:
        return jsonify({'error': 'Gagal memuat dataset'}), 500

    cleaned_df, cleaning_report = clean_dataset(df)

    if cleaned_df is None:
        return jsonify({'error': 'Gagal membersihkan dataset'}), 500

    # Simpan dataset yang telah dibersihkan
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    cleaned_filename = f"cleaned_{timestamp}.csv"
    cleaned_path = os.path.join(current_app.config['PROCESSED_FOLDER'], cleaned_filename)
    cleaned_df.to_csv(cleaned_path, index=False)

    # Update session untuk menggunakan dataset yang sudah bersih
    session['dataset_path'] = cleaned_path
    session['dataset_name'] = f"cleaned_{session.get('dataset_name', 'dataset.csv')}"

    return jsonify({
        'success': True,
        'report': cleaning_report,
        'cleaned_path': cleaned_filename,
        'message': f'Dataset berhasil dibersihkan. {cleaning_report["after"]["rows"]:,} baris tersisa.'
    })


@data_mgmt_bp.route('/reset-dataset', methods=['POST'])
@login_required
def reset_dataset():
    """Reset ke dataset default"""
    session.pop('dataset_path', None)
    session.pop('dataset_name', None)
    session.pop('dataset_rows', None)
    session.pop('dataset_cols', None)
    flash('Dataset direset ke dataset default.', 'info')
    return redirect(url_for('data_management.data_management'))


@data_mgmt_bp.route('/download-cleaned')
@login_required
def download_cleaned():
    """Download dataset yang telah dibersihkan"""
    dataset_path = session.get('dataset_path', current_app.config['DEFAULT_DATASET'])

    if not dataset_path or not os.path.exists(dataset_path):
        flash('Dataset tidak ditemukan.', 'danger')
        return redirect(url_for('data_management.data_management'))

    return send_file(
        dataset_path,
        mimetype='text/csv',
        as_attachment=True,
        download_name='telcoinsight_cleaned_dataset.csv'
    )


@data_mgmt_bp.route('/api/dataset-info')
@login_required
def api_dataset_info():
    """API endpoint untuk info dataset"""
    dataset_path = session.get('dataset_path', current_app.config['DEFAULT_DATASET'])
    df = load_dataset(dataset_path)

    if df is None:
        return jsonify({'error': 'Dataset tidak ditemukan'}), 404

    info = get_dataset_info(df)
    missing = get_missing_value_report(df)
    dup = get_duplicate_report(df)

    return jsonify({
        'info': info,
        'missing_report': missing,
        'duplicate_report': dup,
        'preview': df.head(5).to_dict(orient='records')
    })
