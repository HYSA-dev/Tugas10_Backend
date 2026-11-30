# Farm Management System RESTful API (Polyglot Persistence + Marshmallow Validation & Global Error Handling)

**Tugas Terstruktur 6 — Pertemuan 10 (Pemrograman Backend)**  
**Nama:** Galing Surya Nuralif Alamsya  
**NIM:** 1125102206  
**Program Studi:** Teknik Informatika — STIKOM PGRI Banyuwangi  

---

## Deskripsi Proyek
Sistem backend manajemen pertanian (*Farm Management System*) berbasis **Python Flask** dengan arsitektur *Polyglot Persistence* (**MySQL** via SQLAlchemy untuk data transaksional `owners`, `lands`, `crops`, serta **MongoDB** via PyMongo untuk audit log aktivitas dan pencatatan galat sistem).

Pada pengembangan **Tugas Terstruktur 6 (Pertemuan 10)**, proyek ini ditingkatkan dengan:
1. **Validasi Skema Deklaratif (`Marshmallow`):** Seluruh input payload (`POST` dan `PUT`) divalidasi menggunakan skema terpusat (`OwnerSchema`, `LandSchema`, `CropSchema`, `FarmLogSchema`, `OwnerWithLandSchema`) lengkap dengan validasi tipe data ketat (`strict=True`), batas panjang/rentang nilai, aturan bisnis kustom (`@validates`), dan nilai default otomatis.
2. **Global Error Handling Terpusat (`error_handlers.py`):** Menangani galat HTTP (`400`, `404`, `405`, `422`) maupun eksepsi internal tak terduga (`500 Internal Server Error`) dengan format respons JSON standar tanpa membocorkan *stack trace* sensitif ke klien.
3. **File Logging & Auto-Logging 500 ke MongoDB:** Setiap eksepsi `500` otomatis direkam lengkap beserta *traceback* ke file `logs/app_error.log` dan disimpan ke koleksi `system_error_logs` pada database MongoDB `db_backend_logs`.

---

## Struktur Direktori Proyek
```text
Tugas10/
├── app/
│   ├── models/                # Model SQLAlchemy (Owner, Land, Crop)
│   ├── repositories/          # Akses query database MySQL
│   ├── routes/                # Blueprint endpoint REST API (owners, lands, crops, logs, advanced)
│   ├── schemas/
│   │   └── farm_schemas.py    # Skema validasi Marshmallow & custom @validates
│   ├── services/              # Logika bisnis & transaksi database
│   ├── utils/
│   │   ├── error_handlers.py  # Global Error Handler (400, 404, 405, 422, 500 -> File & MongoDB)
│   │   └── response_helper.py # Helper format JSON seragam & safe JSON parser
│   ├── __init__.py            # Application Factory & registrasi blueprint/error handler
│   └── config.py              # Konfigurasi koneksi MySQL & MongoDB
├── logs/
│   └── app_error.log          # Rekaman log aktivitas & traceback error 500
├── screenshots/               # Dokumentasi hasil pengujian Postman & MongoDB
├── .gitignore
├── README.md
├── requirements.txt
└── run.py
```

---

## Panduan Instalasi & Menjalankan Server

1. **Clone repositori dan masuk ke direktori proyek:**
   ```bash
   git clone <URL_REPO_GITHUB_BARU_KAMU>
   cd Tugas10
   ```
2. **Buat dan aktifkan Virtual Environment (`venv`):**
   ```bash
   python -m venv venv
   source venv/Scripts/activate   # Windows Git Bash
   ```
3. **Instal seluruh dependensi dari `requirements.txt`:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Pastikan layanan MySQL (`db_pertanian`) dan MongoDB (`localhost:27017`) aktif, lalu jalankan server:**
   ```bash
   python run.py
   ```
   Server berjalan pada `http://127.0.0.1:5000`.

---

## Daftar Endpoint Utama

| Modul | Method | Endpoint | Deskripsi |
| :--- | :--- | :--- | :--- |
| **Owners (MySQL)** | `GET`, `POST` | `/api/v1/farm/owners` | Daftar & tambah pemilik lahan (validasi nama & format nomor HP Indonesia) |
| **Owners (MySQL)** | `PUT`, `DELETE` | `/api/v1/farm/owners/<id>` | Perbarui (partial) & hapus data pemilik |
| **Lands (MySQL)** | `GET`, `POST` | `/api/v1/farm/lands` | Daftar & tambah data lahan (validasi luas > 0 & `owner_id` integer) |
| **Lands (MySQL)** | `PUT`, `DELETE` | `/api/v1/farm/lands/<id>` | Perbarui & hapus data lahan |
| **Crops (MySQL)** | `GET`, `POST` | `/api/v1/farm/crops` | Daftar & tambah komoditas tanaman |
| **Activity Logs (MongoDB)** | `GET`, `POST` | `/api/v1/farm/logs` | Riwayat & tambah log aktivitas pertanian (`action` huruf kapital & underscore) |
| **Transaksi & Simulasi** | `POST` | `/api/v1/farm/advanced/owner-with-land` | Transaksi atomik pembuatan Owner + Land sekaligus |
| **Transaksi & Simulasi** | `GET` | `/api/v1/farm/advanced/simulate-error-500` | Simulasi eksepsi internal `500` untuk pengujian *error logging* |

---

## Dokumentasi Pengujian (Positive & Negative Testing)

### 1. Kasus Positif — Input Log Valid (`201 Created`)
Mengirim payload JSON yang memenuhi seluruh aturan skema `FarmLogSchema` ke `POST /api/v1/farm/logs`.
![Positive Valid Log](screenshots/01_positive_valid_log.png)

### 2. Kasus Negatif 1 — Tipe Data Tidak Sesuai (`422 Unprocessable Entity`)
Mengirim string `"bukan-angka"` pada field `area` dan `"abc"` pada `owner_id` ke `POST /api/v1/farm/lands`. Skema menolak sebelum menyentuh database.
![Negative Wrong Datatype](screenshots/02_negative_wrong_datatype_422.png)

### 3. Kasus Negatif 2 — Field Wajib Kosong & Custom Validator Gagal (`422 Unprocessable Entity`)
Mengirim payload tanpa field wajib `name` serta nomor kontak tidak valid (`"12345"`) ke `POST /api/v1/farm/owners`.
![Negative Missing & Custom Validator](screenshots/03_negative_missing_custom_422.png)

### 4. Kasus Negatif 3 — Validasi Skema MongoDB & Format `action` (`422 Unprocessable Entity`)
Mengirim `action` berhuruf kecil dengan spasi dan `metadata` bukan objek JSON ke `POST /api/v1/farm/logs`.
![Negative Mongo Validation](screenshots/04_negative_mongo_validation_422.png)

### 5. Kasus Negatif 4 — Sintaksis JSON Rusak (`400 Bad Request`)
Mengirim JSON terpotong tanpa kurung tutup (`{"name": "Pak Budi",`) sehingga ditangani oleh `parse_json_body()`.
![Negative Malformed JSON](screenshots/05_negative_malformed_json_400.png)

### 6. Kasus Negatif 5 — Global Error Handler `404` & `405`
Mengakses URI yang tidak terdaftar (`404 Not Found`) serta metode HTTP yang tidak diizinkan (`405 Method Not Allowed`) dengan respons JSON seragam.
![Negative 404 and 405](screenshots/06_negative_404_405.png)

### 7. Simulasi Error `500` & Auto-Logging ke MongoDB (`system_error_logs`)
Mengakses `GET /api/v1/farm/advanced/simulate-error-500`. Klien menerima pesan aman `500 Internal Server Error` tanpa *stack trace*, sementara traceback lengkap tercatat di `logs/app_error.log` dan koleksi `system_error_logs` pada MongoDB.
![MongoDB System Error Logs](screenshots/07_mongodb_system_error_logs.png)