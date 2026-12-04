"""
TelcoInsight - Dashboard Routes
Halaman utama Overview Dashboard dengan KPI dan visualisasi
"""

import json
from flask import Blueprint, render_template, request, session, jsonify, current_app
from flask_login import login_required
from services.data_loader import get_active_dataset, apply_filters, get_filter_options
from services.analytics import calculate_kpis, generate_insights
from services import visualization as viz

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    """Halaman Overview Dashboard"""
    df = get_active_dataset(session, current_app.config['DEFAULT_DATASET'])
    filter_options = get_filter_options(df)

    # Ambil filter dari query string
    filters = {
        'contract': request.args.get('contract', 'All'),
        'gender': request.args.get('gender', 'All'),
        'internet_service': request.args.get('internet_service', 'All'),
        'payment_method': request.args.get('payment_method', 'All'),
        'senior_citizen': request.args.get('senior_citizen', 'All'),
        'churn': request.args.get('churn', 'All'),
    }

    filtered_df = apply_filters(df, filters)
    kpis = calculate_kpis(filtered_df)
    insights = generate_insights(filtered_df)

    # Siapkan data chart dalam format JSON
    charts = {
        'donut': json.dumps(viz.donut_chart_churn(filtered_df)),
        'contract': json.dumps(viz.bar_chart_churn_by_contract(filtered_df)),
        'tenure': json.dumps(viz.line_chart_tenure_churn(filtered_df)),
        'payment': json.dumps(viz.bar_chart_payment_churn(filtered_df)),
        'internet': json.dumps(viz.stacked_bar_internet_churn(filtered_df)),
        'monthly_charges': json.dumps(viz.histogram_monthly_charges(filtered_df))
    }

    dataset_name = session.get('dataset_name', 'Telco Customer Churn (Default)')

    return render_template(
        'dashboard.html',
        kpis=kpis,
        charts=charts,
        insights=insights,
        filters=filters,
        filter_options=filter_options,
        active_page='dashboard',
        dataset_name=dataset_name
    )


@dashboard_bp.route('/api/kpis')
@login_required
def api_kpis():
    """API endpoint untuk mengambil KPI secara dinamis (AJAX)"""
    df = get_active_dataset(session, current_app.config['DEFAULT_DATASET'])

    filters = {
        'contract': request.args.get('contract', 'All'),
        'gender': request.args.get('gender', 'All'),
        'internet_service': request.args.get('internet_service', 'All'),
        'payment_method': request.args.get('payment_method', 'All'),
        'senior_citizen': request.args.get('senior_citizen', 'All'),
        'churn': request.args.get('churn', 'All'),
    }

    filtered_df = apply_filters(df, filters)
    kpis = calculate_kpis(filtered_df)
    insights = generate_insights(filtered_df)

    # Charts data
    charts = {
        'donut': viz.donut_chart_churn(filtered_df),
        'contract': viz.bar_chart_churn_by_contract(filtered_df),
        'tenure': viz.line_chart_tenure_churn(filtered_df),
        'payment': viz.bar_chart_payment_churn(filtered_df),
        'internet': viz.stacked_bar_internet_churn(filtered_df),
        'monthly_charges': viz.histogram_monthly_charges(filtered_df)
    }

    return jsonify({'kpis': kpis, 'charts': charts, 'insights': insights})
