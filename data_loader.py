"""
TelcoInsight - Data Loader Service
Memuat dataset CSV, validasi kolom, dan sesi dataset
"""

import pandas as pd
import os
import json
from datetime import datetime


# Kolom yang wajib ada dalam dataset
REQUIRED_COLUMNS = [
    'customerID', 'gender', 'SeniorCitizen', 'Partner', 'Dependents',
    'tenure', 'PhoneService', 'MultipleLines', 'InternetService',
    'OnlineSecurity', 'OnlineBackup', 'DeviceProtection', 'TechSupport',
    'StreamingTV', 'StreamingMovies', 'Contract', 'PaperlessBilling',
    'PaymentMethod', 'MonthlyCharges', 'TotalCharges', 'Churn'
]


def load_dataset(filepath):
    """
    Memuat dataset dari file CSV.
    Returns DataFrame atau None jika gagal.
    """
    try:
        df = pd.read_csv(filepath)
        return df
    except Exception as e:
        print(f"Error memuat dataset: {e}")
        return None


def validate_dataset(df):
    """
    Memvalidasi apakah dataset memiliki kolom yang diperlukan.
    Returns dict: {'valid': bool, 'missing_columns': list, 'message': str}
    """
    if df is None:
        return {'valid': False, 'missing_columns': [], 'message': 'Dataset tidak dapat dimuat.'}

    df_columns = [col.strip() for col in df.columns.tolist()]
    missing = [col for col in REQUIRED_COLUMNS if col not in df_columns]

    if missing:
        return {
            'valid': False,
            'missing_columns': missing,
            'message': f'Kolom tidak lengkap. Missing: {", ".join(missing)}'
        }

    return {
        'valid': True,
        'missing_columns': [],
        'message': 'Dataset valid dan siap digunakan.'
    }


def get_active_dataset(session_data, default_path):
    """
    Mengambil dataset aktif dari session atau dataset default.
    Returns DataFrame.
    """
    filepath = session_data.get('dataset_path', default_path)

    # Gunakan dataset default jika file tidak ada
    if not filepath or not os.path.exists(filepath):
        filepath = default_path

    return load_dataset(filepath)


def apply_filters(df, filters):
    """
    Menerapkan filter pada DataFrame.
    filters: dict dengan key = nama kolom, value = nilai filter
    Returns DataFrame yang sudah difilter.
    """
    if df is None:
        return None

    filtered_df = df.copy()

    # Filter berdasarkan Contract
    if filters.get('contract') and filters['contract'] != 'All':
        filtered_df = filtered_df[filtered_df['Contract'] == filters['contract']]

    # Filter berdasarkan Gender
    if filters.get('gender') and filters['gender'] != 'All':
        filtered_df = filtered_df[filtered_df['gender'] == filters['gender']]

    # Filter berdasarkan Internet Service
    if filters.get('internet_service') and filters['internet_service'] != 'All':
        filtered_df = filtered_df[filtered_df['InternetService'] == filters['internet_service']]

    # Filter berdasarkan Payment Method
    if filters.get('payment_method') and filters['payment_method'] != 'All':
        filtered_df = filtered_df[filtered_df['PaymentMethod'] == filters['payment_method']]

    # Filter berdasarkan Senior Citizen
    if filters.get('senior_citizen') and filters['senior_citizen'] != 'All':
        senior_val = int(filters['senior_citizen'])
        filtered_df = filtered_df[filtered_df['SeniorCitizen'] == senior_val]

    # Filter berdasarkan Churn Status
    if filters.get('churn') and filters['churn'] != 'All':
        filtered_df = filtered_df[filtered_df['Churn'] == filters['churn']]

    return filtered_df


def get_filter_options(df):
    """
    Mengambil opsi unik untuk setiap filter dari dataset.
    Returns dict dengan opsi filter.
    """
    if df is None:
        return {}

    return {
        'contract': sorted(df['Contract'].dropna().unique().tolist()),
        'gender': sorted(df['gender'].dropna().unique().tolist()),
        'internet_service': sorted(df['InternetService'].dropna().unique().tolist()),
        'payment_method': sorted(df['PaymentMethod'].dropna().unique().tolist()),
        'senior_citizen': sorted(df['SeniorCitizen'].dropna().unique().tolist()),
        'churn': sorted(df['Churn'].dropna().unique().tolist())
    }


def get_dataset_info(df):
    """
    Mengambil informasi umum tentang dataset.
    Returns dict berisi metadata dataset.
    """
    if df is None:
        return {}

    return {
        'rows': len(df),
        'columns': len(df.columns),
        'column_names': df.columns.tolist(),
        'memory_usage': f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB",
        'load_time': datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    }
