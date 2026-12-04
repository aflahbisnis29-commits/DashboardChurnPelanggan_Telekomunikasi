"""
TelcoInsight - Visualization Service
Menghasilkan chart data dalam format JSON untuk Plotly.js
"""

import pandas as pd
import numpy as np
import json


# Palet warna tema TelcoInsight (DropX Admin)
COLORS = {
    'churn': '#ef4444',
    'no_churn': '#10b981',
    'primary': '#6366f1',
    'secondary': '#8b5cf6',
    'accent': ['#6366f1', '#8b5cf6', '#10b981', '#f59e0b', '#ec4899', '#ef4444', '#3b82f6'],
    'sequential': ['#eef2ff', '#c7d2fe', '#818cf8', '#6366f1', '#4338ca']
}


def donut_chart_churn(df):
    """Donut chart: perbandingan Churn vs Not Churn"""
    if df is None or 'Churn' not in df.columns:
        return {}

    counts = df['Churn'].value_counts()
    churn_count = int(counts.get('Yes', 0))
    no_churn_count = int(counts.get('No', 0))

    data = {
        'data': [{
            'type': 'pie',
            'hole': 0.55,
            'labels': ['Churn', 'Not Churn'],
            'values': [churn_count, no_churn_count],
            'marker': {'colors': [COLORS['churn'], COLORS['no_churn']]},
            'textinfo': 'label+percent',
            'hovertemplate': '<b>%{label}</b><br>Jumlah: %{value:,}<br>Persentase: %{percent}<extra></extra>'
        }],
        'layout': {
            'showlegend': True,
            'margin': {'t': 20, 'b': 36, 'l': 20, 'r': 20},
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'legend': {'orientation': 'h', 'x': 0.5, 'xanchor': 'center', 'y': -0.05},
            'font': {'family': 'Inter, sans-serif'}
        }
    }
    return data


def bar_chart_churn_by_contract(df):
    """Bar chart: churn berdasarkan jenis kontrak"""
    if df is None or 'Contract' not in df.columns:
        return {}

    grouped = df.groupby('Contract')['Churn'].value_counts().unstack(fill_value=0)
    contracts = grouped.index.tolist()
    churn_vals = [int(grouped.loc[c, 'Yes']) if 'Yes' in grouped.columns else 0 for c in contracts]
    no_churn_vals = [int(grouped.loc[c, 'No']) if 'No' in grouped.columns else 0 for c in contracts]

    data = {
        'data': [
            {
                'type': 'bar',
                'name': 'Churn',
                'x': contracts,
                'y': churn_vals,
                'marker': {'color': COLORS['churn']},
                'hovertemplate': '<b>%{x}</b><br>Churn: %{y:,}<extra></extra>'
            },
            {
                'type': 'bar',
                'name': 'Not Churn',
                'x': contracts,
                'y': no_churn_vals,
                'marker': {'color': COLORS['no_churn']},
                'hovertemplate': '<b>%{x}</b><br>Not Churn: %{y:,}<extra></extra>'
            }
        ],
        'layout': {
            'barmode': 'group',
            'xaxis': {'title': {'text': 'Jenis Kontrak', 'standoff': 10}},
            'yaxis': {'title': 'Jumlah Pelanggan', 'gridcolor': 'rgba(148,163,184,0.15)'},
            'margin': {'t': 42, 'b': 52, 'l': 60, 'r': 20},
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'legend': {'orientation': 'h', 'x': 0.5, 'xanchor': 'center', 'y': 1.12, 'yanchor': 'bottom'},
            'font': {'family': 'Inter, sans-serif'}
        }
    }
    return data


def line_chart_tenure_churn(df):
    """Line chart: distribusi tenure vs churn"""
    if df is None or 'tenure' not in df.columns:
        return {}

    churn_tenure = df[df['Churn'] == 'Yes'].groupby('tenure').size().reset_index(name='count')
    no_churn_tenure = df[df['Churn'] == 'No'].groupby('tenure').size().reset_index(name='count')

    data = {
        'data': [
            {
                'type': 'scatter',
                'mode': 'lines+markers',
                'name': 'Churn',
                'x': churn_tenure['tenure'].tolist(),
                'y': churn_tenure['count'].tolist(),
                'line': {'color': COLORS['churn'], 'width': 2},
                'marker': {'size': 4},
                'hovertemplate': 'Tenure: %{x} bulan<br>Churn: %{y:,}<extra></extra>'
            },
            {
                'type': 'scatter',
                'mode': 'lines+markers',
                'name': 'Not Churn',
                'x': no_churn_tenure['tenure'].tolist(),
                'y': no_churn_tenure['count'].tolist(),
                'line': {'color': COLORS['no_churn'], 'width': 2},
                'marker': {'size': 4},
                'hovertemplate': 'Tenure: %{x} bulan<br>Not Churn: %{y:,}<extra></extra>'
            }
        ],
        'layout': {
            'xaxis': {'title': {'text': 'Tenure (Bulan)', 'standoff': 10}},
            'yaxis': {'title': 'Jumlah Pelanggan', 'gridcolor': 'rgba(148,163,184,0.15)'},
            'margin': {'t': 42, 'b': 52, 'l': 60, 'r': 20},
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'legend': {'orientation': 'h', 'x': 0.5, 'xanchor': 'center', 'y': 1.12, 'yanchor': 'bottom'},
            'font': {'family': 'Inter, sans-serif'}
        }
    }
    return data


def bar_chart_payment_churn(df):
    """Bar chart: churn berdasarkan metode pembayaran"""
    if df is None or 'PaymentMethod' not in df.columns:
        return {}

    grouped = df.groupby('PaymentMethod')['Churn'].apply(
        lambda x: round((x == 'Yes').mean() * 100, 1)
    ).reset_index()
    grouped.columns = ['PaymentMethod', 'ChurnRate']
    grouped = grouped.sort_values('ChurnRate', ascending=True)

    data = {
        'data': [{
            'type': 'bar',
            'orientation': 'h',
            'x': grouped['ChurnRate'].tolist(),
            'y': grouped['PaymentMethod'].tolist(),
            'marker': {
                'color': grouped['ChurnRate'].tolist(),
                'colorscale': [[0, COLORS['no_churn']], [1, COLORS['churn']]],
                'showscale': False
            },
            'text': [f'{v:.1f}%' for v in grouped['ChurnRate'].tolist()],
            'textposition': 'outside',
            'hovertemplate': '<b>%{y}</b><br>Churn Rate: %{x:.1f}%<extra></extra>'
        }],
        'layout': {
            'xaxis': {'title': 'Churn Rate (%)', 'range': [0, 60]},
            'yaxis': {'title': ''},
            'margin': {'t': 20, 'b': 60, 'l': 200, 'r': 60},
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'font': {'family': 'Inter, sans-serif'},
            'xaxis_gridcolor': 'rgba(0,0,0,0.05)'
        }
    }
    return data


def stacked_bar_internet_churn(df):
    """Stacked bar chart: churn berdasarkan jenis layanan internet"""
    if df is None or 'InternetService' not in df.columns:
        return {}

    grouped = df.groupby('InternetService')['Churn'].value_counts(normalize=True).unstack(fill_value=0) * 100
    services = grouped.index.tolist()
    churn_pct = [round(float(grouped.loc[s, 'Yes']), 1) if 'Yes' in grouped.columns else 0 for s in services]
    no_churn_pct = [round(float(grouped.loc[s, 'No']), 1) if 'No' in grouped.columns else 0 for s in services]

    data = {
        'data': [
            {
                'type': 'bar',
                'name': 'Not Churn (%)',
                'x': services,
                'y': no_churn_pct,
                'marker': {'color': COLORS['no_churn']},
                'hovertemplate': '<b>%{x}</b><br>Not Churn: %{y:.1f}%<extra></extra>'
            },
            {
                'type': 'bar',
                'name': 'Churn (%)',
                'x': services,
                'y': churn_pct,
                'marker': {'color': COLORS['churn']},
                'hovertemplate': '<b>%{x}</b><br>Churn: %{y:.1f}%<extra></extra>'
            }
        ],
        'layout': {
            'barmode': 'stack',
            'xaxis': {'title': {'text': 'Layanan Internet', 'standoff': 10}},
            'yaxis': {'title': 'Persentase (%)', 'range': [0, 100], 'gridcolor': 'rgba(148,163,184,0.15)'},
            'margin': {'t': 42, 'b': 52, 'l': 60, 'r': 20},
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'legend': {'orientation': 'h', 'x': 0.5, 'xanchor': 'center', 'y': 1.12, 'yanchor': 'bottom'},
            'font': {'family': 'Inter, sans-serif'}
        }
    }
    return data


def histogram_monthly_charges(df):
    """Histogram: distribusi Monthly Charges"""
    if df is None or 'MonthlyCharges' not in df.columns:
        return {}

    churn_charges = df[df['Churn'] == 'Yes']['MonthlyCharges'].dropna().tolist()
    no_churn_charges = df[df['Churn'] == 'No']['MonthlyCharges'].dropna().tolist()

    data = {
        'data': [
            {
                'type': 'histogram',
                'name': 'Not Churn',
                'x': no_churn_charges,
                'opacity': 0.7,
                'marker': {'color': COLORS['no_churn']},
                'nbinsx': 30,
                'hovertemplate': 'Charges: $%{x}<br>Count: %{y:,}<extra></extra>'
            },
            {
                'type': 'histogram',
                'name': 'Churn',
                'x': churn_charges,
                'opacity': 0.7,
                'marker': {'color': COLORS['churn']},
                'nbinsx': 30,
                'hovertemplate': 'Charges: $%{x}<br>Count: %{y:,}<extra></extra>'
            }
        ],
        'layout': {
            'barmode': 'overlay',
            'xaxis': {'title': {'text': 'Monthly Charges ($)', 'standoff': 10}},
            'yaxis': {'title': 'Jumlah Pelanggan', 'gridcolor': 'rgba(148,163,184,0.15)'},
            'margin': {'t': 42, 'b': 52, 'l': 60, 'r': 20},
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'legend': {'orientation': 'h', 'x': 0.5, 'xanchor': 'center', 'y': 1.12, 'yanchor': 'bottom'},
            'font': {'family': 'Inter, sans-serif'}
        }
    }
    return data


def boxplot_outliers(df):
    """Boxplot untuk deteksi outlier: MonthlyCharges, TotalCharges, tenure"""
    if df is None:
        return {}

    cols = ['MonthlyCharges', 'TotalCharges', 'tenure']
    traces = []

    for col in cols:
        if col in df.columns:
            series = pd.to_numeric(df[col], errors='coerce').dropna()
            traces.append({
                'type': 'box',
                'name': col,
                'y': series.tolist(),
                'boxmean': True,
                'hovertemplate': f'<b>{col}</b><br>Value: %{{y}}<extra></extra>'
            })

    data = {
        'data': traces,
        'layout': {
            'yaxis': {'title': 'Nilai'},
            'margin': {'t': 20, 'b': 60, 'l': 60, 'r': 20},
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'font': {'family': 'Inter, sans-serif'},
            'yaxis_gridcolor': 'rgba(0,0,0,0.05)'
        }
    }
    return data


def correlation_heatmap(df):
    """Heatmap korelasi untuk variabel numerik"""
    if df is None:
        return {}

    df_num = df.copy()
    for col in ['TotalCharges', 'MonthlyCharges', 'tenure']:
        if col in df_num.columns:
            df_num[col] = pd.to_numeric(df_num[col], errors='coerce')

    numeric_df = df_num.select_dtypes(include=[np.number])
    if len(numeric_df.columns) < 2:
        return {}

    corr_matrix = numeric_df.corr().round(3)
    cols = corr_matrix.columns.tolist()
    z_values = corr_matrix.values.tolist()

    data = {
        'data': [{
            'type': 'heatmap',
            'x': cols,
            'y': cols,
            'z': z_values,
            'colorscale': 'RdBu',
            'zmid': 0,
            'text': [[f'{v:.2f}' for v in row] for row in z_values],
            'texttemplate': '%{text}',
            'hovertemplate': '<b>%{x}</b> vs <b>%{y}</b><br>Korelasi: %{z:.3f}<extra></extra>'
        }],
        'layout': {
            'margin': {'t': 20, 'b': 100, 'l': 120, 'r': 20},
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'font': {'family': 'Inter, sans-serif'},
            'xaxis': {'tickangle': -45}
        }
    }
    return data


def histogram_distribution(df, column):
    """Histogram distribusi untuk kolom tertentu"""
    if df is None or column not in df.columns:
        return {}

    values = pd.to_numeric(df[column], errors='coerce').dropna().tolist()

    data = {
        'data': [{
            'type': 'histogram',
            'x': values,
            'marker': {'color': COLORS['primary'], 'opacity': 0.8},
            'nbinsx': 30,
            'hovertemplate': f'{column}: %{{x}}<br>Count: %{{y:,}}<extra></extra>'
        }],
        'layout': {
            'xaxis': {'title': column},
            'yaxis': {'title': 'Frekuensi'},
            'margin': {'t': 20, 'b': 60, 'l': 60, 'r': 20},
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'font': {'family': 'Inter, sans-serif'},
            'yaxis_gridcolor': 'rgba(0,0,0,0.05)'
        }
    }
    return data


def churn_rate_bar(analytics_data, x_key, y_key='churn_rate', title_x=''):
    """
    Generic bar chart untuk churn rate dari dict analytics_data.
    """
    if not analytics_data:
        return {}

    keys = list(analytics_data.keys())
    rates = [analytics_data[k].get(y_key, 0) for k in keys]

    data = {
        'data': [{
            'type': 'bar',
            'x': keys,
            'y': rates,
            'marker': {
                'color': rates,
                'colorscale': [[0, COLORS['no_churn']], [1, COLORS['churn']]],
                'showscale': False
            },
            'text': [f'{r:.1f}%' for r in rates],
            'textposition': 'outside',
            'hovertemplate': f'<b>%{{x}}</b><br>Churn Rate: %{{y:.1f}}%<extra></extra>'
        }],
        'layout': {
            'xaxis': {'title': title_x},
            'yaxis': {'title': 'Churn Rate (%)'},
            'margin': {'t': 30, 'b': 100, 'l': 60, 'r': 20},
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'font': {'family': 'Inter, sans-serif'},
            'xaxis_tickangle': -30,
            'yaxis_gridcolor': 'rgba(0,0,0,0.05)'
        }
    }
    return data
