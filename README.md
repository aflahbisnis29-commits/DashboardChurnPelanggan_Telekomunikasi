# TelcoInsight – Customer Churn Analytics Dashboard

Aplikasi web dashboard analitik interaktif untuk menganalisis tingkat churn pelanggan perusahaan telekomunikasi menggunakan dataset **Telco Customer Churn (IBM)** dari Kaggle.

Dibangun dengan **Python Flask**, **Pandas**, **NumPy**, **SQLite**, **Bootstrap 5**, dan **Plotly.js**.

---

## Fitur Utama

1. **Overview Dashboard**
   - 6 KPI dinamis: Total Pelanggan, Pelanggan Churn, Pelanggan Aktif, Churn Rate (%), Average Monthly Charges, dan Average Customer Tenure.
   - 6 Visualisasi interaktif: Donut Chart Churn, Bar Chart Kontrak, Line Chart Distribusi Tenure, Horizontal Bar Payment Method, Stacked Bar Layanan Internet, dan Histogram Monthly Charges.
   - Filter interaktif real-time (AJAX) untuk Contract, Gender, Internet Service, Payment Method, Senior Citizen, dan Churn Status.

2. **Churn Analysis**
   - Analisis persentase churn mendalam berdasarkan kontrak, metode pembayaran, layanan internet, gender, senior citizen, partner & dependents, rentang tenure, dan rentang monthly charges.

3. **Customer Segmentation**
   - Segmentasi berdasarkan Tenure (*New* 0–12 bln, *Medium* 13–36 bln, *Loyal* >36 bln), Monthly Charges (kuantil 33% & 67%), dan Contract Type.

4. **Exploratory Data Analysis (EDA)**
   - Statistik deskriptif (Mean, Median, Mode, Std Dev, Min, Max).
   - Missing Value Analysis & Duplicate Data Analysis.
   - Outlier Detection menggunakan metode IQR + Boxplot.
   - Correlation Matrix Heatmap & Distribution Histograms.

5. **Business Insights**
   - Insight otomatis berbasis data aktual dengan bahasa deskriptif/korelasional dan rekomendasi strategi bisnis.

6. **Data Management**
   - Upload dataset CSV sendiri dengan drag-and-drop, validasi 21 kolom wajib, preview 10 baris pertama, laporan missing value & duplikat, proses *data cleaning* otomatis (memperbaiki `TotalCharges`, tipe data, duplikat, whitespace), serta download dataset bersih.

7. **Autentikasi & Export**
   - Login, Register, Logout dengan password hashing (`Werkzeug`) dan session management (`Flask-Login`).
   - Export data ke CSV dan Laporan Dashboard ke PDF / Print-ready Report.

---

## Struktur Project

```text
telcoinsight/
├── app.py                  # Entry point aplikasi Flask
├── config.py               # Konfigurasi aplikasi
├── requirements.txt        # Daftar dependensi Python
├── database.db             # Database SQLite (dibuat otomatis)
├── .gitignore
├── README.md
├── data/
│   ├── raw/                # Dataset mentah & hasil upload
│   └── processed/          # Dataset hasil cleaning
├── models/
│   └── user.py             # Model User & inisialisasi SQLite
├── services/
│   ├── data_loader.py      # Load, validasi, & filter dataset
│   ├── data_cleaning.py    # Cleaning, missing values, outlier IQR, statistik
│   ├── analytics.py        # Kalkulasi KPI, segmentasi, & insight generator
│   └── visualization.py    # Generator JSON chart untuk Plotly.js
├── routes/
│   ├── auth.py             # Login, register, logout
│   ├── dashboard.py        # Overview dashboard & API /api/kpis
│   ├── analysis.py         # Churn analysis, segmentation, EDA, insights, about
│   ├── data_management.py  # Upload, preview, clean, reset, download CSV
│   └── export.py           # Export CSV, KPI CSV, dan PDF Report
├── templates/              # Template HTML Jinja2 + Bootstrap 5
└── static/
    ├── css/style.css       # Custom CSS tema Navy Blue & Cyan
    └── js/dashboard.js     # Sidebar toggle, animasi, utilitas
```

---

## Panduan Instalasi & Menjalankan Secara Lokal

### 1. Prasyarat
- Python 3.9 atau lebih baru
- `pip`

### 2. Masuk ke direktori project
```bash
cd telcoinsight
```

### 3. Buat virtual environment (disarankan)
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 4. Install dependensi
```bash
pip install -r requirements.txt
```

### 5. Jalankan aplikasi
```bash
python app.py
```

Aplikasi akan berjalan pada:
**http://127.0.0.1:5000**

---

## Akun Demo untuk Pengujian Lokal

Saat pertama kali dijalankan, aplikasi otomatis membuat database SQLite dan akun demo:
- **Username:** `demo`
- **Password:** `demo123`

Anda juga dapat membuat akun baru melalui halaman **Register**.

---

## Panduan Penggunaan Halaman

1. **Login**: Masuk menggunakan akun demo atau akun yang baru didaftarkan.
2. **Overview Dashboard**: Gunakan dropdown filter di bagian atas untuk melihat perubahan KPI dan 6 grafik secara langsung.
3. **Churn Analysis**: Pelajari persentase churn di setiap kategori demografis dan layanan.
4. **Customer Segmentation**: Lihat perbandingan jumlah pelanggan dan churn rate antar segmen tenure, biaya, dan kontrak.
5. **EDA**: Jelajahi tab Statistik Deskriptif, Missing Values, Outlier Detection, Correlation Matrix, dan Distribution Analysis.
6. **Business Insights**: Baca temuan utama dari data aktif beserta rekomendasi strategi bisnisnya.
7. **Data Management**: Upload file `.csv` baru, jalankan **Data Cleaning** untuk melihat laporan sebelum/sesudah pembersihan, atau unduh hasilnya.
8. **Export**: Klik **Export CSV** atau **Export PDF Report** di sidebar untuk mengunduh data maupun laporan.

---

## Konfigurasi Deployment (Production)

Untuk menjalankan aplikasi di lingkungan produksi (Linux/Cloud):

1. Set environment variable `SECRET_KEY`:
   ```bash
   export SECRET_KEY="ganti-dengan-secret-key-yang-kuat"
   ```
2. Jalankan menggunakan **Gunicorn**:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app()"
   ```
3. (Opsional) Jika ingin menghasilkan file `.pdf` langsung di server tanpa dialog print browser, install `weasyprint`:
   ```bash
   pip install weasyprint
   ```
