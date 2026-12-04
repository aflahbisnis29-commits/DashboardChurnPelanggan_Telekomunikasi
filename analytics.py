"""
TelcoInsight - Analytics Service
Fungsi-fungsi kalkulasi KPI dan metrik analitik churn
"""

import pandas as pd
import numpy as np


def calculate_kpis(df):
    """
    Menghitung KPI utama dashboard.
    Returns dict berisi semua KPI.
    """
    if df is None or len(df) == 0:
        return {
            'total_customers': 0,
            'churn_customers': 0,
            'active_customers': 0,
            'churn_rate': 0.0,
            'avg_monthly_charges': 0.0,
            'avg_tenure': 0.0
        }

    total = len(df)
    churn = len(df[df['Churn'] == 'Yes'])
    active = total - churn
    churn_rate = round((churn / total * 100), 2) if total > 0 else 0.0
    avg_monthly = round(df['MonthlyCharges'].mean(), 2) if 'MonthlyCharges' in df.columns else 0.0
    avg_tenure = round(df['tenure'].mean(), 1) if 'tenure' in df.columns else 0.0

    return {
        'total_customers': total,
        'churn_customers': churn,
        'active_customers': active,
        'churn_rate': churn_rate,
        'avg_monthly_charges': avg_monthly,
        'avg_tenure': avg_tenure
    }


def churn_by_contract(df):
    """Churn berdasarkan jenis kontrak"""
    if df is None or 'Contract' not in df.columns:
        return {}

    result = df.groupby('Contract').apply(
        lambda x: {
            'total': len(x),
            'churn': int((x['Churn'] == 'Yes').sum()),
            'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
        }
    ).to_dict()

    return result


def churn_by_payment_method(df):
    """Churn berdasarkan metode pembayaran"""
    if df is None or 'PaymentMethod' not in df.columns:
        return {}

    result = df.groupby('PaymentMethod').apply(
        lambda x: {
            'total': len(x),
            'churn': int((x['Churn'] == 'Yes').sum()),
            'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
        }
    ).to_dict()

    return result


def churn_by_internet_service(df):
    """Churn berdasarkan layanan internet"""
    if df is None or 'InternetService' not in df.columns:
        return {}

    result = df.groupby('InternetService').apply(
        lambda x: {
            'total': len(x),
            'churn': int((x['Churn'] == 'Yes').sum()),
            'not_churn': int((x['Churn'] == 'No').sum()),
            'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
        }
    ).to_dict()

    return result


def churn_by_gender(df):
    """Churn berdasarkan gender"""
    if df is None or 'gender' not in df.columns:
        return {}

    result = df.groupby('gender').apply(
        lambda x: {
            'total': len(x),
            'churn': int((x['Churn'] == 'Yes').sum()),
            'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
        }
    ).to_dict()

    return result


def churn_by_senior_citizen(df):
    """Churn berdasarkan status senior citizen"""
    if df is None or 'SeniorCitizen' not in df.columns:
        return {}

    result = df.groupby('SeniorCitizen').apply(
        lambda x: {
            'total': len(x),
            'churn': int((x['Churn'] == 'Yes').sum()),
            'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
        }
    ).to_dict()

    # Rename keys menjadi label yang lebih deskriptif
    renamed = {}
    for k, v in result.items():
        label = 'Senior Citizen' if k == 1 else 'Non-Senior'
        renamed[label] = v

    return renamed


def churn_by_partner_dependents(df):
    """Churn berdasarkan Partner dan Dependents"""
    if df is None:
        return {}

    result = {}

    if 'Partner' in df.columns:
        partner_data = df.groupby('Partner').apply(
            lambda x: {
                'total': len(x),
                'churn': int((x['Churn'] == 'Yes').sum()),
                'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
            }
        ).to_dict()
        result['Partner'] = partner_data

    if 'Dependents' in df.columns:
        dep_data = df.groupby('Dependents').apply(
            lambda x: {
                'total': len(x),
                'churn': int((x['Churn'] == 'Yes').sum()),
                'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
            }
        ).to_dict()
        result['Dependents'] = dep_data

    return result


def churn_by_tenure_range(df):
    """Churn berdasarkan rentang tenure"""
    if df is None or 'tenure' not in df.columns:
        return {}

    # Bagi tenure ke dalam rentang
    bins = [0, 12, 24, 36, 48, 60, 999]
    labels = ['0-12', '13-24', '25-36', '37-48', '49-60', '60+']

    df_copy = df.copy()
    df_copy['tenure_range'] = pd.cut(df_copy['tenure'], bins=bins, labels=labels, right=True)

    result = df_copy.groupby('tenure_range', observed=True).apply(
        lambda x: {
            'total': len(x),
            'churn': int((x['Churn'] == 'Yes').sum()),
            'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
        }
    ).to_dict()

    return {str(k): v for k, v in result.items()}


def churn_by_monthly_charges_range(df):
    """Churn berdasarkan rentang Monthly Charges"""
    if df is None or 'MonthlyCharges' not in df.columns:
        return {}

    bins = [0, 30, 50, 70, 90, 999]
    labels = ['< 30', '30-50', '50-70', '70-90', '> 90']

    df_copy = df.copy()
    df_copy['charges_range'] = pd.cut(df_copy['MonthlyCharges'], bins=bins, labels=labels, right=True)

    result = df_copy.groupby('charges_range', observed=True).apply(
        lambda x: {
            'total': len(x),
            'churn': int((x['Churn'] == 'Yes').sum()),
            'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
        }
    ).to_dict()

    return {str(k): v for k, v in result.items()}


def tenure_distribution(df):
    """Distribusi tenure vs churn"""
    if df is None or 'tenure' not in df.columns:
        return {}

    churn_df = df[df['Churn'] == 'Yes']
    no_churn_df = df[df['Churn'] == 'No']

    # Kelompokkan per bulan
    churn_tenure = churn_df.groupby('tenure').size().reset_index(name='count')
    no_churn_tenure = no_churn_df.groupby('tenure').size().reset_index(name='count')

    return {
        'churn': {'tenure': churn_tenure['tenure'].tolist(), 'count': churn_tenure['count'].tolist()},
        'no_churn': {'tenure': no_churn_tenure['tenure'].tolist(), 'count': no_churn_tenure['count'].tolist()}
    }


def monthly_charges_distribution(df):
    """Distribusi Monthly Charges"""
    if df is None or 'MonthlyCharges' not in df.columns:
        return {}

    charges = df['MonthlyCharges'].dropna().tolist()
    churn_charges = df[df['Churn'] == 'Yes']['MonthlyCharges'].dropna().tolist()
    no_churn_charges = df[df['Churn'] == 'No']['MonthlyCharges'].dropna().tolist()

    return {
        'all': charges,
        'churn': churn_charges,
        'no_churn': no_churn_charges
    }


def get_customer_segmentation(df):
    """
    Segmentasi pelanggan berdasarkan tenure, monthly charges, dan contract.
    Returns dict dengan info setiap segmen.
    """
    if df is None:
        return {}

    result = {}

    # ---- Segmentasi berdasarkan Tenure ----
    if 'tenure' in df.columns:
        df_copy = df.copy()
        df_copy['tenure_segment'] = pd.cut(
            df_copy['tenure'],
            bins=[-1, 12, 36, 999],
            labels=['New Customer (0-12 bln)', 'Medium Customer (13-36 bln)', 'Loyal Customer (>36 bln)']
        )
        tenure_seg = df_copy.groupby('tenure_segment', observed=True).apply(
            lambda x: {
                'count': len(x),
                'churn': int((x['Churn'] == 'Yes').sum()),
                'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
            }
        ).to_dict()
        result['tenure_segmentation'] = {str(k): v for k, v in tenure_seg.items()}

    # ---- Segmentasi berdasarkan Monthly Charges ----
    if 'MonthlyCharges' in df.columns:
        df_copy = df.copy()
        low_thresh = df_copy['MonthlyCharges'].quantile(0.33)
        high_thresh = df_copy['MonthlyCharges'].quantile(0.67)

        def classify_charges(x):
            if x <= low_thresh:
                return f'Low (≤ {low_thresh:.0f})'
            elif x <= high_thresh:
                return f'Medium ({low_thresh:.0f}-{high_thresh:.0f})'
            else:
                return f'High (> {high_thresh:.0f})'

        df_copy['charges_segment'] = df_copy['MonthlyCharges'].apply(classify_charges)
        charges_seg = df_copy.groupby('charges_segment').apply(
            lambda x: {
                'count': len(x),
                'churn': int((x['Churn'] == 'Yes').sum()),
                'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
            }
        ).to_dict()
        result['charges_segmentation'] = charges_seg

    # ---- Segmentasi berdasarkan Contract Type ----
    if 'Contract' in df.columns:
        contract_seg = df.groupby('Contract').apply(
            lambda x: {
                'count': len(x),
                'churn': int((x['Churn'] == 'Yes').sum()),
                'churn_rate': round((x['Churn'] == 'Yes').mean() * 100, 2)
            }
        ).to_dict()
        result['contract_segmentation'] = contract_seg

    return result


def generate_insights(df):
    """
    Menghasilkan insight bisnis berdasarkan data aktual.
    Returns list of insight dict.
    """
    if df is None or len(df) == 0:
        return []

    insights = []
    total = len(df)

    # ---- Insight 1: Kontrak dengan churn rate tertinggi ----
    if 'Contract' in df.columns:
        contract_churn = df.groupby('Contract')['Churn'].apply(
            lambda x: round((x == 'Yes').mean() * 100, 1)
        ).sort_values(ascending=False)
        highest_contract = contract_churn.index[0]
        highest_rate = contract_churn.iloc[0]
        lowest_contract = contract_churn.index[-1]
        lowest_rate = contract_churn.iloc[-1]

        insights.append({
            'id': 1,
            'title': 'Kontrak Bulanan Memiliki Churn Rate Tertinggi',
            'icon': 'fa-file-contract',
            'color': 'danger',
            'description': (
                f'Pelanggan dengan kontrak <strong>{highest_contract}</strong> memiliki keterkaitan '
                f'terkuat dengan churn, dengan churn rate sebesar <strong>{highest_rate}%</strong>. '
                f'Sebaliknya, kontrak <strong>{lowest_contract}</strong> memiliki churn rate terendah '
                f'yaitu <strong>{lowest_rate}%</strong>.'
            ),
            'data': contract_churn.to_dict(),
            'chart_type': 'bar',
            'recommendation': (
                'Pertimbangkan untuk menawarkan program insentif atau diskon kepada pelanggan '
                f'berstatus kontrak {highest_contract} agar bersedia beralih ke kontrak jangka panjang. '
                'Hal ini berhubungan dengan penurunan kemungkinan churn secara signifikan.'
            )
        })

    # ---- Insight 2: Metode Pembayaran ----
    if 'PaymentMethod' in df.columns:
        pay_churn = df.groupby('PaymentMethod')['Churn'].apply(
            lambda x: round((x == 'Yes').mean() * 100, 1)
        ).sort_values(ascending=False)
        highest_pay = pay_churn.index[0]
        highest_pay_rate = pay_churn.iloc[0]

        insights.append({
            'id': 2,
            'title': 'Metode Pembayaran Electronic Check Berhubungan dengan Churn Tinggi',
            'icon': 'fa-credit-card',
            'color': 'warning',
            'description': (
                f'Pelanggan yang menggunakan metode pembayaran <strong>{highest_pay}</strong> '
                f'memiliki keterkaitan dengan churn rate tertinggi sebesar <strong>{highest_pay_rate}%</strong>. '
                'Pola ini perlu diperhatikan dalam strategi retensi pelanggan.'
            ),
            'data': pay_churn.to_dict(),
            'chart_type': 'bar',
            'recommendation': (
                f'Evaluasi pengalaman pelanggan yang menggunakan {highest_pay}. '
                'Pertimbangkan untuk menawarkan program reward atau kemudahan pembayaran '
                'otomatis untuk kelompok ini guna meningkatkan retensi.'
            )
        })

    # ---- Insight 3: Tenure dan Churn ----
    if 'tenure' in df.columns:
        new_cust = df[df['tenure'] <= 12]
        new_churn_rate = round((new_cust['Churn'] == 'Yes').mean() * 100, 1) if len(new_cust) > 0 else 0
        loyal_cust = df[df['tenure'] > 36]
        loyal_churn_rate = round((loyal_cust['Churn'] == 'Yes').mean() * 100, 1) if len(loyal_cust) > 0 else 0
        new_pct = round(len(new_cust) / total * 100, 1)

        insights.append({
            'id': 3,
            'title': 'Pelanggan Baru Memiliki Keterkaitan Churn Rate Lebih Tinggi',
            'icon': 'fa-clock',
            'color': 'info',
            'description': (
                f'Pelanggan dengan masa berlangganan ≤12 bulan (<strong>{len(new_cust):,}</strong> pelanggan, '
                f'{new_pct}% dari total) memiliki churn rate sebesar <strong>{new_churn_rate}%</strong>. '
                f'Dibandingkan pelanggan loyal (tenure > 36 bulan) yang hanya memiliki churn rate '
                f'<strong>{loyal_churn_rate}%</strong>.'
            ),
            'data': {'new': new_churn_rate, 'loyal': loyal_churn_rate},
            'chart_type': 'comparison',
            'recommendation': (
                'Fokuskan program onboarding dan dukungan pelanggan pada 12 bulan pertama. '
                'Program loyalitas khusus pelanggan baru berhubungan dengan peningkatan '
                'retensi jangka panjang yang signifikan.'
            )
        })

    # ---- Insight 4: Monthly Charges dan Churn ----
    if 'MonthlyCharges' in df.columns:
        churn_avg = round(df[df['Churn'] == 'Yes']['MonthlyCharges'].mean(), 2)
        no_churn_avg = round(df[df['Churn'] == 'No']['MonthlyCharges'].mean(), 2)
        diff = round(churn_avg - no_churn_avg, 2)

        insights.append({
            'id': 4,
            'title': 'Pelanggan Churn Memiliki Monthly Charges Lebih Tinggi',
            'icon': 'fa-dollar-sign',
            'color': 'primary',
            'description': (
                f'Rata-rata Monthly Charges pelanggan yang churn adalah <strong>\${churn_avg}</strong>, '
                f'sedangkan pelanggan yang tidak churn rata-rata <strong>\${no_churn_avg}</strong>. '
                f'Terdapat perbedaan sebesar <strong>\${diff}</strong>, yang menunjukkan keterkaitan '
                f'antara biaya bulanan tinggi dengan kemungkinan churn.'
            ),
            'data': {'churn_avg': churn_avg, 'no_churn_avg': no_churn_avg},
            'chart_type': 'comparison',
            'recommendation': (
                'Tinjau struktur harga dan nilai layanan yang diberikan. Pelanggan dengan biaya '
                'tinggi mungkin merasa kurang mendapatkan nilai sepadan. Pertimbangkan penawaran '
                'paket bundling atau diskon loyalitas untuk segmen ini.'
            )
        })

    # ---- Insight 5: Internet Service dan Churn ----
    if 'InternetService' in df.columns:
        inet_churn = df.groupby('InternetService')['Churn'].apply(
            lambda x: round((x == 'Yes').mean() * 100, 1)
        ).sort_values(ascending=False)
        highest_inet = inet_churn.index[0]
        highest_inet_rate = inet_churn.iloc[0]

        insights.append({
            'id': 5,
            'title': f'Layanan Internet {highest_inet} Berhubungan dengan Churn Tertinggi',
            'icon': 'fa-wifi',
            'color': 'secondary',
            'description': (
                f'Pelanggan dengan layanan internet <strong>{highest_inet}</strong> memiliki '
                f'churn rate tertinggi sebesar <strong>{highest_inet_rate}%</strong>. '
                'Ini menunjukkan perlunya evaluasi kualitas dan nilai layanan pada segmen ini.'
            ),
            'data': inet_churn.to_dict(),
            'chart_type': 'bar',
            'recommendation': (
                f'Lakukan survei kepuasan pelanggan pada pengguna layanan {highest_inet}. '
                'Evaluasi apakah ada masalah kualitas, harga, atau layanan dukungan teknis '
                'yang berhubungan dengan tingginya tingkat churn pada segmen ini.'
            )
        })

    return insights
