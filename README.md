<div align="center">

# 🏭 DTG — Digital Twin Gudang

### Sistem Pemantauan Suhu & Asap Gudang Secara Real-Time Berbasis 3D Digital Twin

![Status](https://img.shields.io/badge/Sprint-3%20(Implementasi)-2ea44f?style=for-the-badge)
![Mata Kuliah](https://img.shields.io/badge/Mata%20Kuliah-Rekayasa%20Perangkat%20Lunak-orange?style=for-the-badge)
![Tech](https://img.shields.io/badge/Python%20Flask%20%7C%20Three.js%20%7C%20SQLite-0284c7?style=for-the-badge)

</div>

---

## ✨ Tentang Proyek

**DTG (Digital Twin Gudang)** adalah aplikasi pemantauan keselamatan gudang yang merepresentasikan kondisi fisik zona-zona gudang ke dalam **visualisasi 3D interaktif** (*digital twin*) berbasis web. Setiap zona memantau **suhu (°C)** dan **kadar asap (ppm)** secara berkala melalui REST API.

Apabila suatu zona melewati ambang batas **Waspada** atau **Bahaya**, model 3D langsung memberikan indikator visual (perubahan warna zona, kedipan lampu sensor, kenaikan termometer 3D, kepulan partikel asap, dan banner peringatan) serta mencatat riwayat kejadian ke dalam database alarm.

---

## 🎯 Fitur Utama

| Fitur | Deskripsi |
|---|---|
| 🧊 **Visualisasi Gudang 3D** | Representasi 3D interaktif per zona (rak, sensor plafon, termometer, efek asap) menggunakan **Three.js** dengan kontrol putar, zoom, dan pilih zona. |
| 🌡️ **Monitoring Suhu & Asap** | Pembacaan suhu (°C) dan kadar asap (ppm) tiap zona diperbarui otomatis setiap 2 detik dari backend API. |
| 🚦 **Status Tiga Level** | Evaluasi otomatis kondisi **Aman** 🟢, **Waspada** 🟡, dan **Bahaya** 🔴 per zona. |
| 🚨 **Alarm & Penanganan** | Kondisi bahaya dicatat otomatis ke SQLite (`waretwin.db`), ditampilkan di panel *Alarm Terbaru*, dan dapat ditandai selesai oleh Admin. |
| ⚙️ **Ambang Batas Per Zona** | Admin dapat mengatur batas suhu dan asap berbeda untuk tiap zona (misalnya preset *Ruang Dingin* 15/25 °C vs *Standar* 35/45 °C) serta menambah/mengedit/menghapus zona. |
| 🔐 **Keamanan Admin & Sensor** | Pengaturan sistem dilindungi **Login Admin** (token Bearer), dan pengiriman data sensor (`POST /api/sensor`) dilindungi **API Key** (`X-API-Key`). |
| 🧪 **Simulator & Mode Demo** | Dilengkapi `simulator.py` sebagai pengganti hardware IoT dan **Mode Demo** bawaan di browser (termasuk kontrol paksa kondisi zona untuk presentasi). |

---

## 🛠️ Teknologi yang Digunakan

- **Backend:** Python 3, Flask, Flask-CORS, Werkzeug (hashing password), SQLite (`waretwin.db`)
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla), Three.js (`three.min.js`)
- **Simulator Sensor:** Python (`requests`)

---

## 🚦 Ambang Batas Status (Default)

| Status | Kondisi Suhu | Kondisi Kadar Asap | Keterangan |
|---|---|---|---|
| 🟢 **Aman** | `< 35 °C` **dan** | `< 300 ppm` | Kondisi gudang normal |
| 🟡 **Waspada** | `35 – 45 °C` **atau** | `300 – 600 ppm` | Peringatan dini |
| 🔴 **Bahaya** | `> 45 °C` **atau** | `> 600 ppm` | Potensi kebakaran; memicu pencatatan alarm |

> **Catatan:** Nilai di atas adalah nilai *default* awal. **Admin** dapat mengubah ambang batas secara spesifik untuk setiap zona melalui menu **⚙ Pengaturan** setelah login.

---

## 🚀 Cara Menjalankan Aplikasi

### 1. Persiapan Lingkungan
Pastikan **Python 3** sudah terpasang, lalu instal library yang dibutuhkan:

```bash
pip install flask flask-cors requests
```

### 2. Jalankan Backend API (`app.py`)
Masuk ke folder aplikasi (`app.py`, `index.html`, `simulator.py`, dll.), lalu jalankan server Flask:

```bash
python app.py
```

Server aktif di `http://127.0.0.1:5000` dan otomatis menyiapkan tabel database `waretwin.db` beserta 4 zona awal (*Zona A–D*).

### 3. Jalankan Simulator Sensor (`simulator.py`)
Buka terminal baru pada folder yang sama, lalu jalankan simulator untuk mengirim data sensor secara berkala:

```bash
python simulator.py
```

### 4. Buka Dashboard 3D
Buka file `index.html` di browser (atau jalankan lewat Live Server / `python -m http.server 8000`).

- **Pemantauan Langsung:** Dashboard langsung terhubung ke API (**Mode LIVE**). Jika backend tidak dijalankan, dashboard otomatis masuk ke **Mode DEMO** dengan panel **Kontrol Simulasi**.
- **Login Admin:** Klik tombol **🔒 Login Admin** di kanan atas untuk mengatur ambang batas zona, mengelola zona, melihat/mengganti API key sensor, dan menangani alarm.
  - Username default: `admin`
  - Password default: `admin123` *(disarankan segera diganti lewat tab **Keamanan & Akun**)*

---

## 🔌 Ringkasan Endpoint API

| Method | Endpoint | Akses | Fungsi |
|---|---|---|---|
| `GET` | `/api/zona/terbaru` | Publik | Mengambil data terbaru, ambang batas, dan status tiap zona |
| `GET` | `/api/zona/<id>/riwayat` | Publik | Riwayat pembacaan sensor satu zona |
| `GET` | `/api/alarm` | Publik | Daftar 50 alarm terbaru |
| `POST` | `/api/sensor` | Sensor (`X-API-Key`) | Menerima data `{zona_id, suhu, asap}` dan mencatat alarm bila bahaya |
| `POST` | `/api/auth/login` | Publik | Login admin dan mendapatkan token sesi |
| `POST` | `/api/auth/logout` | Admin (`Bearer`) | Menghapus sesi admin aktif |
| `POST` | `/api/zona` | Admin (`Bearer`) | Menambah zona baru |
| `PUT` | `/api/zona/<id>` | Admin (`Bearer`) | Mengubah nama, deskripsi, atau ambang batas zona |
| `DELETE` | `/api/zona/<id>` | Admin (`Bearer`) | Menghapus zona |
| `POST` | `/api/alarm/<id>/selesai` | Admin (`Bearer`) | Menandai alarm sudah ditangani |
| `DELETE` | `/api/alarm` | Admin (`Bearer`) | Membersihkan riwayat alarm |
| `GET` / `POST` | `/api/pengaturan/sensor-key` | Admin (`Bearer`) | Melihat atau memperbarui API key sensor |

---

## 📄 Dokumentasi Proyek

### Dokumen Sprint 1 (`Sprint-1/`)

| # | Dokumen | Keterangan |
|---|---|---|
| 1 | 📋 [Project Charter](Sprint-1/project-charter.md) | Latar belakang, tujuan, ruang lingkup, dan risiko proyek |
| 2 | 🧮 [Perhitungan Function Point](Sprint-1/function-point.md) | Estimasi ukuran fungsionalitas perangkat lunak |
| 3 | 📝 [Product Backlog](Sprint-1/product-backlog.md) | Daftar *user story* dan target pekerjaan |
| 4 | 🧩 [System Design](Sprint-1/system-design.md) | Arsitektur sistem, alur proses, dan rancangan data |
| 5 | 🎨 [Desain UI/UX](Sprint-1/ui-design.md) | Wireframe, palet warna, dan alur antarmuka pengguna |

### Diagram UML Sprint 2 (`Sprint-2/`)

| # | Diagram | Keterangan |
|---|---|---|
| 1 | 🌐 [Context Diagram](Sprint-2/1_context-diagram.png) | Batas sistem dan aliran data antara sensor, sistem DTG, dan pengguna |
| 2 | 👥 [Use Case Diagram](Sprint-2/2_Use-Case%20Diagram.drawio.png) | Interaksi aktor dengan fitur-fitur di dalam sistem |
| 3 | 🔄 [Activity Diagram](Sprint-2/3_Activity-Diagram-DTG.png) | Alur kerja pembacaan sensor, evaluasi ambang batas, hingga pemicuan alarm |
| 4 | ⏱️ [Sequence Diagram](Sprint-2/4_sequence-diagram.png) | Urutan komunikasi antar komponen (*sensor, backend, database, dashboard*) |
| 5 | 🗂️ [Class Diagram](Sprint-2/5_class-diagram.png) | Struktur entitas/kelas utama dan relasinya dalam sistem |
| 6 | 🚦 [State Diagram](Sprint-2/6_State-Diagram-DTG.png) | Perubahan status kondisi zona (Aman, Waspada, Bahaya) |
| 7 | ☁️ [Deployment Diagram](Sprint-2/7_deployment-diagram.png) | Penempatan perangkat keras, server, klien, dan jalur komunikasi |
| 8 | 🔌 [Component Diagram](Sprint-2/8_component-diagram.png) | Modularitas dan ketergantungan antarkomponen sistem |

---

## 📁 Struktur Repository

```text
Kelompok-5-Digital-Twin-Gudang-Pemantauan-Suhu-Asap-Secara-Real-Time/
├── README.md
├── Sprint-1/                  # Dokumen perencanaan & analisis (Markdown)
│   ├── project-charter.md
│   ├── function-point.md
│   ├── product-backlog.md
│   ├── system-design.md
│   └── ui-design.md
├── Sprint-2/                  # Diagram perancangan UML (PNG)
│   ├── 1_context-diagram.png
│   ├── 2_Use-Case Diagram.drawio.png
│   ├── 3_Activity-Diagram-DTG.png
│   ├── 4_sequence-diagram.png
│   ├── 5_class-diagram.png
│   ├── 6_State-Diagram-DTG.png
│   ├── 7_deployment-diagram.png
│   └── 8_component-diagram.png
├── sprint-3/                  # Arsip / deliverable Sprint 3
│   └── DTG.rar
├── app.py                     # Backend REST API (Flask + SQLite)
├── simulator.py               # Simulator sensor suhu & asap
├── index.html                 # Halaman utama dashboard 3D & modal admin
├── style.css                  # Gaya antarmuka glassmorphism
├── app.js                     # Logika Three.js 3D, polling API, mode demo & admin
├── three.min.js               # Library Three.js
└── waretwin.db                # Database SQLite (zona, data_sensor, alarm, admin)
```

---

## 🗓️ Roadmap Pengembangan

- [x] **Sprint 1** — Project setup, perancangan awal, dan analisis kebutuhan ([`Sprint-1/`](Sprint-1))
- [x] **Sprint 2** — Perancangan diagram UML lengkap ([`Sprint-2/`](Sprint-2))
- [x] **Sprint 3** — Implementasi backend API, database SQLite, simulator sensor, visualisasi 3D Digital Twin, pengaturan ambang batas per zona, dan autentikasi admin
- [ ] **Sprint 4** — Pengujian menyeluruh, finalisasi dokumentasi, dan rilis produk

---

## 👥 Anggota Tim (Kelompok 5)

| No | Nama | NIM | Akun GitHub | Peran |
|:---:|---|:---:|---|---|
| **1** | Muhammad Rizky Syaban | 240504081 | [@Iksyaban14](https://github.com/Iksyaban14) | Project Charter & Project Setup |
| **2** | Muhammad Arby | 240504089 | [@Arby2464](https://github.com/Arby2464) | Product Backlog & System Design |
| **3** | Muhammad Fazil Fayyaz | 240504084 | [@FazilFayyaz](https://github.com/FazilFayyaz) | Function Point & Desain UI/UX |

---

<div align="center">

**Universitas Samudera** · Program Studi Informatika  
Mata Kuliah Rekayasa Perangkat Lunak · 2026

</div>
