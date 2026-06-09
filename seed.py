"""
Seed database dengan data awal:
- 1 akun admin
- 3 jurusan
- 8 hobi
Jalankan sekali: python seed.py
"""
from run import app
from app import db
from app.models import User, Jurusan, Hobi

with app.app_context():
    db.create_all()

    # ── Admin ──────────────────────────────────────
    if not User.query.filter_by(role="admin").first():
        admin = User(username="admin", email="admin@siregma.ac.id", role="admin")
        admin.set_password("Admin1234!")
        db.session.add(admin)
        print("Admin dibuat: admin@siregma.ac.id / Admin1234!")

    # ── Jurusan ────────────────────────────────────
    jurusan_data = [
        ("IF",  "Informatika",          "Fakultas Teknik", 80),
        ("SI",  "Sistem Informasi",     "Fakultas Teknik", 80),
        ("TI",  "Teknologi Informasi",  "Fakultas Teknik", 60),
    ]
    for kode, nama, fak, kuota in jurusan_data:
        if not Jurusan.query.filter_by(kode=kode).first():
            db.session.add(Jurusan(kode=kode, nama=nama, fakultas=fak, kuota=kuota))
            print(f"Jurusan ditambahkan: {nama}")

    # ── Hobi ───────────────────────────────────────
    hobi_data = [
        ("Membaca",   "Edukasi"),
        ("Olahraga",  "Fisik"),
        ("Musik",     "Seni"),
        ("Gaming",    "Digital"),
        ("Memasak",   "Keterampilan"),
        ("Traveling", "Petualangan"),
        ("Fotografi", "Seni"),
        ("Coding",    "Digital"),
    ]
    for nama, kat in hobi_data:
        if not Hobi.query.filter_by(nama=nama).first():
            db.session.add(Hobi(nama=nama, kategori=kat))
            print(f"Hobi ditambahkan: {nama}")

    db.session.commit()
    print("\nSeeding selesai!")
