"""
TelcoInsight - Export Routes
Export data ke CSV dan laporan ke PDF
"""

import os
import io
import json
from datetime import datetime
from flask import (
    Blueprint, request, session, jsonify, send_file,
    current_app, make_response
)
from flask_login import login_required, current_user
from services.data_loader import get_active_dataset, apply_filters
from services.analytics import calculate_kpis, generate_insights

export_bp = Blueprint('export', __name__)


@export_bp.route('/export/csv')
@login_required
def export_csv():
    """Export dataset yang sedang digunakan ke CSV"""
    df = get_active_dataset(session, current_app.config['DEFAULT_DATASET'])

    if df is None:
        return jsonify({'error': 'Dataset tidak tersedia'}), 404

    # Terapkan filter jika ada
    filters = {
        'contract': request.args.get('contract', 'All'),
        'gender': request.args.get('gender', 'All'),
        'internet_service': request.args.get('internet_service', 'All'),
        'payment_method': request.args.get('payment_method', 'All'),
        'senior_citizen': request.args.get('senior_citizen', 'All'),
        'churn': request.args.get('churn', 'All'),
    }

    filtered_df = apply_filters(df, filters)

    # Konversi ke CSV
    csv_buffer = io.StringIO()
    filtered_df.to_csv(csv_buffer, index=False)
    csv_content = csv_buffer.getvalue()

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"telcoinsight_data_{timestamp}.csv"

    response = make_response(csv_content)
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = f'attachment; filename={filename}'

    return response


@export_bp.route('/export/kpi-csv')
@login_required
def export_kpi_csv():
    """Export ringkasan KPI ke CSV"""
    df = get_active_dataset(session, current_app.config['DEFAULT_DATASET'])

    if df is None:
        return jsonify({'error': 'Dataset tidak tersedia'}), 404

    kpis = calculate_kpis(df)
    insights = generate_insights(df)

    # Buat ringkasan
    import pandas as pd
    summary_data = {
        'Metrik': [
            'Total Pelanggan', 'Pelanggan Churn', 'Pelanggan Aktif',
            'Churn Rate (%)', 'Rata-rata Monthly Charges ($)',
            'Rata-rata Tenure (Bulan)', 'Tanggal Export'
        ],
        'Nilai': [
            kpis['total_customers'],
            kpis['churn_customers'],
            kpis['active_customers'],
            kpis['churn_rate'],
            kpis['avg_monthly_charges'],
            kpis['avg_tenure'],
            datetime.now().strftime('%d/%m/%Y %H:%M')
        ]
    }

    df_summary = pd.DataFrame(summary_data)

    csv_buffer = io.StringIO()
    df_summary.to_csv(csv_buffer, index=False)
    csv_content = csv_buffer.getvalue()

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"telcoinsight_kpi_{timestamp}.csv"

    response = make_response(csv_content)
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = f'attachment; filename={filename}'

    return response


@export_bp.route('/export/pdf')
@login_required
def export_pdf():
    """
    Export laporan dashboard ke PDF menggunakan HTML template.
    Menggunakan WeasyPrint atau xhtml2pdf jika tersedia.
    Jika tidak ada, tampilkan halaman print-friendly.
    """
    df = get_active_dataset(session, current_app.config['DEFAULT_DATASET'])

    if df is None:
        return jsonify({'error': 'Dataset tidak tersedia'}), 404

    kpis = calculate_kpis(df)
    insights = generate_insights(df)

    from services.analytics import (
        churn_by_contract, churn_by_payment_method,
        churn_by_internet_service, churn_by_tenure_range
    )

    report_data = {
        'kpis': kpis,
        'insights': insights,
        'contract_data': churn_by_contract(df),
        'payment_data': churn_by_payment_method(df),
        'internet_data': churn_by_internet_service(df),
        'tenure_data': churn_by_tenure_range(df),
        'generated_at': datetime.now().strftime('%d %B %Y, %H:%M WIB'),
        'dataset_name': session.get('dataset_name', 'Telco Customer Churn (Default)'),
        'generated_by': current_user.username
    }

    # Coba gunakan WeasyPrint
    try:
        from weasyprint import HTML
        from flask import render_template_string

        # Render template untuk PDF
        from flask import render_template
        html_content = render_template('pdf_report.html', **report_data)
        pdf_bytes = HTML(string=html_content).write_pdf()

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"telcoinsight_report_{timestamp}.pdf"

        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
    except ImportError:
        # Jika WeasyPrint tidak tersedia, tampilkan HTML print-friendly
        from flask import render_template
        html_content = render_template('pdf_report.html', **report_data)
        response = make_response(html_content)
        response.headers['Content-Type'] = 'text/html; charset=utf-8'
        return response
