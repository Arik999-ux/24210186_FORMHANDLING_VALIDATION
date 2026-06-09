# 🎓 SIREGMA v2.0 — Sistem Registrasi Mahasiswa Baru

Aplikasi web registrasi mahasiswa baru level industri menggunakan **Flask** (Python),
dengan arsitektur MVC, database SQLAlchemy, autentikasi, dan dashboard admin lengkap.

---

## 📁 Struktur Folder

```
siregma_v2/
├── run.py                          # Entry point — jalankan ini
├── seed.py                         # Isi database awal (admin + jurusan + hobi)
├── requirements.txt                # Semua library Python
├── .gitignore
│
├── app/
│   ├── __init__.py                 # App factory + inisialisasi extensions
│   ├── config.py                   # Konfigurasi dev & production
│   ├── models/
│   │   └── __init__.py             # Semua model: User, Mahasiswa, Biodata, dll
│   ├── controllers/
│   │   ├── main_controller.py      # Route landing page
│   │   ├── auth_controller.py      # Login, Register, Logout
│   │   ├── mhs_controller.py       # Dashboard, Profil, Status mahasiswa
│   │   └── admin_controller.py     # Dashboard admin, CRUD, export CSV
│   └── utils/
│       └── user_loader.py          # Flask-Login user loader
│
├── templates/
│   ├── base.html                   # Layout utama (sidebar, flash, topbar)
│   ├── main/
│   │   └── landing.html            # Halaman publik
│   ├── auth/
│   │   ├── login.html              # Form login
│   │   └── register.html           # Form registrasi multi-step
│   ├── mahasiswa/
│   │   ├── dashboard.html          # Dashboard mahasiswa
│   │   ├── profil.html             # Edit profil & biodata
│   │   └── status.html             # Status pendaftaran + timeline
│   └── admin/
│       ├── dashboard.html          # Dashboard admin + chart
│       ├── mahasiswa_list.html     # Tabel mahasiswa + search + pagination
│       ├── mahasiswa_detail.html   # Detail + kelola status pendaftaran
│       ├── jurusan_list.html       # Tabel jurusan + kuota
│       └── jurusan_form.html       # Form tambah/edit jurusan
│
└── static/
    ├── css/
    │   └── main.css                # Dark academic premium CSS
    ├── js/
    │   ├── main.js                 # Sidebar toggle, flash dismiss, radio/checkbox
    │   └── register.js             # Multi-step, password strength, NIM validator
    └── img/
        └── uploads/                # Foto profil mahasiswa (auto-created)
```

---

## 🚀 CARA MENJALANKAN — STEP BY STEP

### STEP 1 — Buka folder di VS Code
```
File → Open Folder → pilih folder siregma_v2
```

### STEP 2 — Buka Terminal di VS Code
```
Terminal → New Terminal  (atau Ctrl + `)
```

### STEP 3 — Buat virtual environment
```bash
python -m venv venv
```

### STEP 4 — Aktifkan virtual environment
```bash
# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```
> ✅ Berhasil jika di awal baris terminal muncul **(venv)**

### STEP 5 — Install semua library
```bash
pip install -r requirements.txt
```
> ⏳ Tunggu sampai semua selesai (sekitar 1-2 menit)

### STEP 6 — Isi database awal (wajib sekali)
```bash
python seed.py
```
> Perintah ini membuat:
> - Akun admin: **admin@siregma.ac.id / Admin1234!**
> - 3 jurusan (Informatika, Sistem Informasi, Teknologi Informasi)
> - 8 data hobi

### STEP 7 — Jalankan aplikasi
```bash
python run.py
```

### STEP 8 — Buka di browser
```
http://127.0.0.1:5000
```

---

## 🔐 Akun Demo

| Role      | Email                    | Password   |
|-----------|--------------------------|------------|
| Admin     | admin@siregma.ac.id      | Admin1234! |
| Mahasiswa | daftar akun baru lewat / | —          |

---

## ✅ Fitur Lengkap

| Fitur                          | Detail                                      |
|--------------------------------|---------------------------------------------|
| Landing page publik            | Stats, jurusan, cara daftar, CTA            |
| Registrasi multi-step          | 3 langkah dengan progress indicator         |
| Login & Logout                 | Flask-Login, session, remember me           |
| Password hashing               | Flask-Bcrypt, bcrypt algorithm              |
| OOP class Mahasiswa            | validasi(), cek_nim(), tampilkan_info()     |
| Validasi lengkap               | Nama, NIM, Email, Password, Jurusan, Alamat |
| Flash Message                  | Success, error, warning, info               |
| Dashboard mahasiswa            | Data diri, status, riwayat pendaftaran      |
| Timeline status pendaftaran    | Menunggu → Verifikasi → Keputusan final     |
| Edit profil + upload foto      | Ganti foto, biodata, hobi                   |
| Dashboard admin                | Chart.js, statistik real-time               |
| Kelola mahasiswa               | Search, pagination, detail, update status   |
| Kelola jurusan                 | CRUD jurusan, monitor kuota                 |
| Export CSV                     | Download data semua mahasiswa               |
| RBAC                           | Admin vs Mahasiswa role                     |
| Database SQLite (dev)          | Flask-SQLAlchemy ORM                        |
| Responsive mobile              | Sidebar collapse, grid adaptif              |

---

## ⚠️ HAL PENTING SAAT EKSEKUSI

1. **JANGAN tutup terminal** selama app berjalan
2. **`python seed.py` harus dijalankan sekali** sebelum `run.py`
3. **Jika ada error import**, pastikan venv sudah aktif (ada tulisan `(venv)`)
4. **Jika port 5000 sudah dipakai**, tambah port di `run.py`:
   ```python
   app.run(debug=True, port=5001)
   ```
5. **Upload ke GitHub**: exclude folder `venv/`, `__pycache__/`, dan `siregma.db`

---

## 🛠️ Teknologi

| Layer    | Teknologi                               |
|----------|-----------------------------------------|
| Backend  | Python 3.x + Flask 3.0                  |
| ORM      | Flask-SQLAlchemy + SQLite               |
| Auth     | Flask-Login + Flask-Bcrypt              |
| Template | Jinja2                                  |
| Frontend | CSS vanilla (dark theme) + Chart.js     |
| Migrasi  | Flask-Migrate (Alembic)                 |
