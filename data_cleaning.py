"""
TelcoInsight - Data Cleaning Service
Membersihkan dataset: missing values, duplikat, tipe data, dan validasi
"""

import pandas as pd
import numpy as np


def clean_dataset(df):
    """
    Fungsi utama untuk membersihkan dataset Telco Churn.
    Returns: (cleaned_df, cleaning_report)
    """
    if df is None:
        return None, {'error': 'Dataset tidak valid'}

    report = {
        'before': {},
        'after': {},
        'actions': []
    }

    # ---- SEBELUM CLEANING ----
    report['before']['rows'] = int(len(df))
    report['before']['columns'] = int(len(df.columns))
    report['before']['missing_values'] = int(df.isnull().sum().sum())
    report['before']['duplicates'] = int(df.duplicated().sum())
    report['before']['dtypes'] = df.dtypes.astype(str).to_dict()

    cleaned = df.copy()

    # 1. Hapus kolom customerID dari analisis (simpan sebagai index referensi)
    # Kolom customerID tetap ada tapi tidak digunakan dalam kalkulasi

    # 2. Perbaiki TotalCharges: konversi ke numerik, tangani spasi/string kosong
    if 'TotalCharges' in cleaned.columns:
        before_tc_null = cleaned['TotalCharges'].isnull().sum()
        cleaned['TotalCharges'] = cleaned['TotalCharges'].replace(r'^\s*$', np.nan, regex=True)
        cleaned['TotalCharges'] = pd.to_numeric(cleaned['TotalCharges'], errors='coerce')
        after_tc_null = cleaned['TotalCharges'].isnull().sum()
        new_nulls = after_tc_null - before_tc_null
        if new_nulls > 0:
            report['actions'].append(f"TotalCharges: {new_nulls} nilai tidak valid dikonversi ke NaN")

    # 3. Perbaiki MonthlyCharges: pastikan numerik
    if 'MonthlyCharges' in cleaned.columns:
        cleaned['MonthlyCharges'] = pd.to_numeric(cleaned['MonthlyCharges'], errors='coerce')

    # 4. Perbaiki tenure: pastikan integer
    if 'tenure' in cleaned.columns:
        cleaned['tenure'] = pd.to_numeric(cleaned['tenure'], errors='coerce')

    # 5. Perbaiki SeniorCitizen: pastikan integer (0 atau 1)
    if 'SeniorCitizen' in cleaned.columns:
        cleaned['SeniorCitizen'] = pd.to_numeric(cleaned['SeniorCitizen'], errors='coerce').fillna(0).astype(int)

    # 6. Isi missing value TotalCharges dengan median
    if 'TotalCharges' in cleaned.columns:
        null_count = cleaned['TotalCharges'].isnull().sum()
        if null_count > 0:
            median_val = cleaned['TotalCharges'].median()
            cleaned['TotalCharges'] = cleaned['TotalCharges'].fillna(median_val)
            report['actions'].append(f"TotalCharges: {null_count} missing value diisi dengan median ({median_val:.2f})")

    # 7. Hapus baris duplikat
    dup_count = cleaned.duplicated().sum()
    if dup_count > 0:
        cleaned = cleaned.drop_duplicates()
        report['actions'].append(f"Dihapus {dup_count} baris duplikat")

    # 8. Trim whitespace pada kolom string
    str_cols = cleaned.select_dtypes(include='object').columns
    for col in str_cols:
        cleaned[col] = cleaned[col].str.strip()

    # 9. Standardisasi nilai Churn
    if 'Churn' in cleaned.columns:
        cleaned['Churn'] = cleaned['Churn'].str.strip()

    # ---- SETELAH CLEANING ----
    report['after']['rows'] = int(len(cleaned))
    report['after']['columns'] = int(len(cleaned.columns))
    report['after']['missing_values'] = int(cleaned.isnull().sum().sum())
    report['after']['duplicates'] = int(cleaned.duplicated().sum())
    report['after']['dtypes'] = cleaned.dtypes.astype(str).to_dict()
    report['after']['rows_removed'] = int(report['before']['rows'] - report['after']['rows'])

    if not report['actions']:
        report['actions'].append('Dataset sudah bersih, tidak ada perubahan signifikan.')

    return cleaned, report


def get_missing_value_report(df):
    """
    Laporan missing value per kolom.
    Returns list of dict: [{'column', 'missing_count', 'missing_pct', 'dtype'}]
    """
    if df is None:
        return []

    report = []
    total_rows = len(df)

    for col in df.columns:
        missing = df[col].isnull().sum()
        pct = (missing / total_rows * 100) if total_rows > 0 else 0
        report.append({
            'column': col,
            'missing_count': int(missing),
            'missing_pct': round(pct, 2),
            'dtype': str(df[col].dtype)
        })

    return report


def get_duplicate_report(df):
    """
    Laporan data duplikat.
    Returns dict: {'total_rows', 'duplicate_count', 'duplicate_pct'}
    """
    if df is None:
        return {}

    total = len(df)
    dups = df.duplicated().sum()

    return {
        'total_rows': total,
        'duplicate_count': int(dups),
        'duplicate_pct': round((dups / total * 100) if total > 0 else 0, 2)
    }


def detect_outliers_iqr(df, columns):
    """
    Deteksi outlier menggunakan metode IQR.
    Returns dict: {column: {'q1', 'q3', 'iqr', 'lower_bound', 'upper_bound', 'outlier_count'}}
    """
    outlier_report = {}

    for col in columns:
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors='coerce').dropna()
        if len(series) == 0:
            continue
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = series[(series < lower) | (series > upper)]

        outlier_report[col] = {
            'q1': round(float(q1), 2),
            'q3': round(float(q3), 2),
            'iqr': round(float(iqr), 2),
            'lower_bound': round(float(lower), 2),
            'upper_bound': round(float(upper), 2),
            'outlier_count': int(len(outliers)),
            'outlier_pct': round(len(outliers) / len(series) * 100, 2)
        }

    return outlier_report


def get_descriptive_stats(df):
    """
    Statistik deskriptif untuk kolom numerik.
    Returns dict: {column: {mean, median, mode, std, min, max}}
    """
    df_num = df.copy()
    for col in ['TotalCharges', 'MonthlyCharges', 'tenure']:
        if col in df_num.columns:
            df_num[col] = pd.to_numeric(df_num[col], errors='coerce')

    numeric_cols = df_num.select_dtypes(include=[np.number]).columns
    stats = {}

    for col in numeric_cols:
        series = df_num[col].dropna()
        if len(series) == 0:
            continue
        mode_vals = series.mode()
        mode_val = float(mode_vals.iloc[0]) if len(mode_vals) > 0 else None

        stats[col] = {
            'mean': round(float(series.mean()), 4),
            'median': round(float(series.median()), 4),
            'mode': round(mode_val, 4) if mode_val is not None else None,
            'std': round(float(series.std()), 4),
            'min': round(float(series.min()), 4),
            'max': round(float(series.max()), 4),
            'count': int(series.count())
        }

    return stats
