"""
TelcoInsight - Analysis Routes
Halaman Churn Analysis, Segmentasi, EDA, dan Business Insights
"""

import json
from flask import Blueprint, render_template, request, session, jsonify, current_app
from flask_login import login_required
from services.data_loader import get_active_dataset, apply_filters, get_filter_options
from services.analytics import (
    churn_by_contract, churn_by_payment_method, churn_by_internet_service,
    churn_by_gender, churn_by_senior_citizen, churn_by_partner_dependents,
    churn_by_tenure_range, churn_by_monthly_charges_range,
    get_customer_segmentation, generate_insights
)
from services.data_cleaning import (
    get_missing_value_report, get_duplicate_report,
    detect_outliers_iqr, get_descriptive_stats
)
from services import visualization as viz

analysis_bp = Blueprint('analysis', __name__)


@analysis_bp.route('/churn-analysis')
@login_required
def churn_analysis():
    """Halaman Churn Analysis mendalam"""
    df = get_active_dataset(session, current_app.config['DEFAULT_DATASET'])
    filter_options = get_filter_options(df)

    filters = {
        'contract': request.args.get('contract', 'All'),
        'gender': request.args.get('gender', 'All'),
        'internet_service': request.args.get('internet_service', 'All'),
        'payment_method': request.args.get('payment_method', 'All'),
        'senior_citizen': request.args.get('senior_citizen', 'All'),
        'churn': request.args.get('churn', 'All'),
    }

    filtered_df = apply_filters(df, filters)

    # Kalkulasi data analisis
    contract_data = churn_by_contract(filtered_df)
    payment_data = churn_by_payment_method(filtered_df)
    internet_data = churn_by_internet_service(filtered_df)
    gender_data = churn_by_gender(filtered_df)
    senior_data = churn_by_senior_citizen(filtered_df)
    partner_data = churn_by_partner_dependents(filtered_df)
    tenure_data = churn_by_tenure_range(filtered_df)
    charges_data = churn_by_monthly_charges_range(filtered_df)

    # Charts
    charts = {
        'contract_rate': json.dumps(viz.churn_rate_bar(contract_data, 'contract', title_x='Jenis Kontrak')),
        'payment_rate': json.dumps(viz.churn_rate_bar(payment_data, 'payment', title_x='Metode Pembayaran')),
        'internet_rate': json.dumps(viz.churn_rate_bar(internet_data, 'internet', title_x='Layanan Internet')),
        'gender_rate': json.dumps(viz.churn_rate_bar(gender_data, 'gender', title_x='Gender')),
        'senior_rate': json.dumps(viz.churn_rate_bar(senior_data, 'senior', title_x='Status')),
        'tenure_rate': json.dumps(viz.churn_rate_bar(tenure_data, 'tenure_range', title_x='Rentang Tenure')),
        'charges_rate': json.dumps(viz.churn_rate_bar(charges_data, 'charges_range', title_x='Monthly Charges')),
        'stacked_internet': json.dumps(viz.stacked_bar_internet_churn(filtered_df))
    }

    dataset_name = session.get('dataset_name', 'Telco Customer Churn (Default)')

    return render_template(
        'churn_analysis.html',
        contract_data=contract_data,
        payment_data=payment_data,
        internet_data=internet_data,
        gender_data=gender_data,
        senior_data=senior_data,
        partner_data=partner_data,
        tenure_data=tenure_data,
        charges_data=charges_data,
        charts=charts,
        filters=filters,
        filter_options=filter_options,
        active_page='churn_analysis',
        dataset_name=dataset_name
    )


@analysis_bp.route('/segmentation')
@login_required
def segmentation():
    """Halaman Customer Segmentation"""
    df = get_active_dataset(session, current_app.config['DEFAULT_DATASET'])
    filter_options = get_filter_options(df)

    segmentation_data = get_customer_segmentation(df)

    # Charts segmentasi
    tenure_seg = segmentation_data.get('tenure_segmentation', {})
    charges_seg = segmentation_data.get('charges_segmentation', {})
    contract_seg = segmentation_data.get('contract_segmentation', {})

    charts = {
        'tenure_seg': json.dumps(viz.churn_rate_bar(tenure_seg, 'segment', title_x='Segmen Tenure')),
        'charges_seg': json.dumps(viz.churn_rate_bar(charges_seg, 'segment', title_x='Segmen Charges')),
        'contract_seg': json.dumps(viz.churn_rate_bar(contract_seg, 'segment', title_x='Jenis Kontrak'))
    }

    dataset_name = session.get('dataset_name', 'Telco Customer Churn (Default)')

    return render_template(
        'segmentation.html',
        segmentation_data=segmentation_data,
        tenure_seg=tenure_seg,
        charges_seg=charges_seg,
        contract_seg=contract_seg,
        charts=charts,
        filter_options=filter_options,
        active_page='segmentation',
        dataset_name=dataset_name
    )


@analysis_bp.route('/eda')
@login_required
def eda():
    """Halaman Exploratory Data Analysis"""
    df = get_active_dataset(session, current_app.config['DEFAULT_DATASET'])

    # Statistik deskriptif
    desc_stats = get_descriptive_stats(df)

    # Missing value
    missing_report = get_missing_value_report(df)

    # Duplikat
    dup_report = get_duplicate_report(df)

    # Outlier IQR
    outlier_report = detect_outliers_iqr(df, ['MonthlyCharges', 'TotalCharges', 'tenure'])

    # Charts EDA
    charts = {
        'boxplot': json.dumps(viz.boxplot_outliers(df)),
        'corr_heatmap': json.dumps(viz.correlation_heatmap(df)),
        'hist_tenure': json.dumps(viz.histogram_distribution(df, 'tenure')),
        'hist_monthly': json.dumps(viz.histogram_distribution(df, 'MonthlyCharges')),
        'hist_total': json.dumps(viz.histogram_distribution(df, 'TotalCharges'))
    }

    dataset_name = session.get('dataset_name', 'Telco Customer Churn (Default)')

    return render_template(
        'eda.html',
        desc_stats=desc_stats,
        missing_report=missing_report,
        dup_report=dup_report,
        outlier_report=outlier_report,
        charts=charts,
        active_page='eda',
        dataset_name=dataset_name
    )


@analysis_bp.route('/insights')
@login_required
def insights():
    """Halaman Business Insights"""
    df = get_active_dataset(session, current_app.config['DEFAULT_DATASET'])
    filter_options = get_filter_options(df)

    filters = {
        'contract': request.args.get('contract', 'All'),
        'gender': request.args.get('gender', 'All'),
        'internet_service': request.args.get('internet_service', 'All'),
    }

    from services.data_loader import apply_filters
    filtered_df = apply_filters(df, filters)

    # Generate insights dari data aktual
    insights_data = generate_insights(filtered_df)

    # Siapkan chart untuk setiap insight
    from services.analytics import (
        churn_by_contract, churn_by_payment_method, churn_by_internet_service,
        churn_by_tenure_range
    )

    charts = {
        'contract_insight': json.dumps(viz.churn_rate_bar(
            churn_by_contract(filtered_df), 'contract', title_x='Jenis Kontrak'
        )),
        'payment_insight': json.dumps(viz.churn_rate_bar(
            churn_by_payment_method(filtered_df), 'payment', title_x='Metode Pembayaran'
        )),
        'tenure_insight': json.dumps(viz.churn_rate_bar(
            churn_by_tenure_range(filtered_df), 'tenure', title_x='Rentang Tenure (Bulan)'
        )),
        'internet_insight': json.dumps(viz.churn_rate_bar(
            churn_by_internet_service(filtered_df), 'internet', title_x='Layanan Internet'
        )),
        'charges_comparison': json.dumps(viz.histogram_monthly_charges(filtered_df))
    }

    dataset_name = session.get('dataset_name', 'Telco Customer Churn (Default)')

    return render_template(
        'insights.html',
        insights=insights_data,
        charts=charts,
        filters=filters,
        filter_options=filter_options,
        active_page='insights',
        dataset_name=dataset_name
    )


@analysis_bp.route('/about')
@login_required
def about():
    """Halaman About Dataset"""
    df = get_active_dataset(session, current_app.config['DEFAULT_DATASET'])

    dataset_info = {
        'rows': len(df) if df is not None else 0,
        'columns': len(df.columns) if df is not None else 0,
        'column_names': df.columns.tolist() if df is not None else []
    }

    dataset_name = session.get('dataset_name', 'Telco Customer Churn (Default)')

    return render_template(
        'about.html',
        dataset_info=dataset_info,
        active_page='about',
        dataset_name=dataset_name
    )
