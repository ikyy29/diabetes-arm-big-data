# Proyek Big Data & Data Mining — Association Rule Mining (ARM) Pasien Diabetes

Proyek kelompok (4 orang) untuk menemukan pola kemunculan bersama pada data pasien diabetes di rumah sakit menggunakan Association Rule Mining (FP-Growth di PySpark MLlib).

## Lingkungan & Versi Perangkat Lunak

- **Python:** `3.14.3`
- **PySpark:** `4.3.0` (`py4j==0.10.9.9`)
- **Java (JDK/JRE):** `24.0.2` (PySpark 4.x membutuhkan Java 17 atau lebih baru)
- Daftar lengkap dependensi Python tercatat di `requirements.txt` (`pandas==3.0.2`, `numpy==2.4.4`, `pyarrow==26.0.1`, `matplotlib==3.10.9`, `networkx==3.6.1`, `ipykernel==7.2.0`, `nbformat==5.10.4`, `nbconvert==7.17.1`).

## Cara Menjalankan Pipeline Notebook (Berurutan)

Pastikan `data/raw/diabetic_data.csv` tersedia dan `java -version` berjalan normal. Jalankan notebook `02` sampai `05` secara berurutan dari root workspace (atau jalankan `01_eksplorasi.ipynb` terlebih dahulu untuk audit data mentah):

```powershell
# (Opsional) 1. Eksplorasi data mentah
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/01_eksplorasi.ipynb

# 2. Pembersihan data & pembentukan transaksi (menghasilkan data/processed/transaksi.parquet)
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/02_pembersihan.ipynb

# 3. ARM pola umum (FP-Growth PySpark + validasi 50/50)
python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 notebooks/03_arm.ipynb

# 4. Analisis profil readmisi & ARM menuju readmit_30
python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 notebooks/04_readmisi.ipynb

# 5. Verifikasi independen murni Pandas (tanpa Spark) + audit referensi PDF
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/05_verifikasi.ipynb
```

Atau buka Jupyter (`python -m jupyter notebook`) dan jalankan sel secara berurutan dari `notebooks/02_pembersihan.ipynb` hingga `notebooks/05_verifikasi.ipynb`. Untuk menghasilkan ulang grafik jaringan top-10 non-`dx_250` beresolusi 200 DPI setelah tahap 3:

```powershell
python src/plot_jaringan_top10.py
```

## Catatan Penting (Asumsi Kondisi Pulang)

- Kode kondisi pemulangan pada `discharge_disposition_id` merupakan **asumsi** yang bersumber dari pengetahuan umum dataset UCI Diabetes (*Health Facts*), karena berkas pemetaan `IDS_mapping.csv` tidak tersedia di workspace dan `docs/description.pdf` tidak mencantumkan angka kode ID tersebut:
  - ID `{11, 13, 14, 19, 20, 21}` diasumsikan sebagai kunjungan berakhir meninggal atau dirujuk ke *hospice* sehingga dibuang sebelum pemilihan kunjungan pertama per pasien.
  - ID `1` diasumsikan sebagai pasien dipulangkan ke rumah (*discharged to home*).
- Semua aturan asosiasi menunjukkan kemunculan bersama (*co-occurrence*), **bukan hubungan sebab-akibat** dan **bukan diagnosis medis**.

## Struktur Folder

- `docs/` — Template tugas, dokumentasi dataset (`description.pdf`), dan referensi.
  - `docs/materi/` — Materi kuliah pendukung.
- `data/` — Penyimpanan dataset mentah dan hasil prapemrosesan.
  - `data/raw/` — Data mentah asli (*read-only*, jangan diubah).
  - `data/processed/` — Data bersih hasil prapemrosesan (`transaksi.parquet`, `transaksi_contoh.csv`).
- `notebooks/` — Jupyter Notebook eksperimen (`01_eksplorasi.ipynb` s.d. `05_verifikasi.ipynb`).
- `src/` — Skrip kode sumber pendukung (mis. `plot_jaringan_top10.py`).
- `outputs/` — Luaran hasil eksperimen.
  - `outputs/tables/` — Tabel ringkasan, metrik, aturan asosiasi, dan hasil verifikasi.
  - `outputs/figures/` — Grafik dan visualisasi data.
  - `outputs/archive_v1/` — Arsip luaran versi awal (sebelum pengecualian meninggal/hospice).
- `report/` — Draf dan berkas laporan akhir proyek.
