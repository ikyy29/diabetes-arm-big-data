# Proyek Big Data & Data Mining
## Konteks
Tugas kuliah kelompok (4 orang). Topik: Association Rule Mining (ARM) untuk
menemukan pola yang sering muncul bersamaan pada pasien diabetes di rumah sakit
(item akan ditentukan setelah dataset dipilih: diagnosis, penyakit penyerta,
obat, atau gejala). Template tugas dan rubrik ada di docs/. Rubrik menilai
kespesifikan dan kelogisan, bukan panjang. Bahasa laporan: Indonesia.
## Metode
- ARM dengan FP-Growth (PySpark MLlib), Apriori sebagai pembanding.
- Satu baris/kunjungan = satu transaksi; satu diagnosis/obat/gejala = satu item.
- Metrik: support, confidence, lift. Validasi dengan membagi data jadi dua bagian.
## Keputusan pembersihan (notebooks/02_pembersihan.ipynb)
1. Baca data/raw/diabetic_data.csv dengan na_values=["?"]; data/raw/ tidak diubah.
2. Buang kunjungan meninggal/hospice dengan discharge_disposition_id in {11, 13, 14, 19, 20, 21} terlebih dahulu (ASUMSI dari pengetahuan umum dataset UCI karena IDS_mapping.csv tidak ada; wajib diverifikasi).
3. Ambil kunjungan PERTAMA per patient_nbr (urut encounter_id naik).
4. Diagnosis: diag_1..diag_3 diubah ke 3 digit (250.xx menjadi 250; kode numerik 1-2 digit diberi nol di depan), "?" dibuang, kode kembar dalam satu kunjungan dibuang, awalan "dx_".
5. Obat: item hanya jika nilainya Steady/Up/Down, awalan "med_". Kolom examide dan citoglipton dibuang.
6. Diagnosis dan obat digabung menjadi satu daftar item unik per kunjungan.
7. Kunjungan dengan kurang dari 2 item dibuang.
8. Tambahkan kolom kelas readmit_30 (1 jika readmitted == "<30", selain itu 0) dan kolom profil (time_in_hospital, num_medications, num_lab_procedures, number_diagnoses, number_inpatient, age, discharge_disposition_id, A1Cresult, change).
9. Hasil: data/processed/transaksi.parquet (encounter_id, patient_nbr, items berupa list, readmit_30, dan 9 kolom profil) dan data/processed/transaksi_contoh.csv (200 baris untuk pengecekan).
## Aturan kerja
1. Jangan mengarang angka. Semua angka harus berasal dari data dan skrip yang bisa dijalankan ulang.
2. Jangan mengubah isi data/raw/. Hasil bersih disimpan ke data/processed/.
3. Catat setiap langkah pembersihan (berapa baris dibuang dan alasannya).
4. Set random seed dan tulis versi library di requirements.txt.
5. Aturan asosiasi bukan sebab-akibat dan bukan diagnosis; tulis begitu di laporan.
6. Jangan pernah menampilkan, menyimpan di kode, atau commit token/kredensial.
7. Tanya dulu sebelum mengunduh berkas lebih dari 500 MB atau memasang paket besar.
8. Setelah tiap tahap, tulis ringkasan: apa yang dikerjakan, temuan, dan hal yang meragukan.
