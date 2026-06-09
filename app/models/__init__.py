"""
SIREGMA — Models (ORM dengan Flask-SQLAlchemy)
Struktur sesuai ERD: User, Mahasiswa, Jurusan, Biodata, Hobi, Pendaftaran
"""
import re
from datetime import datetime
from flask_login import UserMixin
from app import db, bcrypt


# ── Pivot table: Mahasiswa <-> Hobi (Many-to-Many) ──────────────────────────
mahasiswa_hobi = db.Table(
    "mahasiswa_hobi",
    db.Column("mahasiswa_id", db.Integer, db.ForeignKey("mahasiswa.id"), primary_key=True),
    db.Column("hobi_id",      db.Integer, db.ForeignKey("hobi.id"),      primary_key=True),
)


# ── Model: User (untuk autentikasi) ─────────────────────────────────────────
class User(UserMixin, db.Model):
    __tablename__ = "user"

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role          = db.Column(db.String(20),  default="mahasiswa")  # mahasiswa | admin
    aktif         = db.Column(db.Boolean, default=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    mahasiswa = db.relationship("Mahasiswa", backref="user", uselist=False)

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role == "admin"

    def __repr__(self):
        return f"<User {self.username}>"


# ── Model: Jurusan ───────────────────────────────────────────────────────────
class Jurusan(db.Model):
    __tablename__ = "jurusan"

    id       = db.Column(db.Integer, primary_key=True)
    kode     = db.Column(db.String(10),  unique=True, nullable=False)
    nama     = db.Column(db.String(100), nullable=False)
    fakultas = db.Column(db.String(100), nullable=False)
    kuota    = db.Column(db.Integer, default=100)
    aktif    = db.Column(db.Boolean, default=True)

    pendaftaran = db.relationship("Pendaftaran", backref="jurusan", lazy=True)

    def jumlah_pendaftar(self):
        return Pendaftaran.query.filter_by(jurusan_id=self.id).count()

    def sisa_kuota(self):
        return self.kuota - self.jumlah_pendaftar()

    def __repr__(self):
        return f"<Jurusan {self.nama}>"


# ── Model: Hobi ──────────────────────────────────────────────────────────────
class Hobi(db.Model):
    __tablename__ = "hobi"

    id       = db.Column(db.Integer, primary_key=True)
    nama     = db.Column(db.String(50), unique=True, nullable=False)
    kategori = db.Column(db.String(50), default="Umum")

    def __repr__(self):
        return f"<Hobi {self.nama}>"


# ── Model: Mahasiswa (OOP — class utama sesuai tugas) ───────────────────────
class Mahasiswa(db.Model):
    __tablename__ = "mahasiswa"

    id            = db.Column(db.Integer, primary_key=True)
    user_id       = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    nim           = db.Column(db.String(10), unique=True, nullable=False)
    nama_lengkap  = db.Column(db.String(150), nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    status        = db.Column(db.String(20), default="aktif")
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    biodata     = db.relationship("Biodata",     backref="mahasiswa", uselist=False, cascade="all, delete-orphan")
    pendaftaran = db.relationship("Pendaftaran", backref="mahasiswa", lazy=True,     cascade="all, delete-orphan")
    hobi        = db.relationship("Hobi",        secondary=mahasiswa_hobi, backref="mahasiswa")

    # ── Validasi (OOP — sesuai ketentuan tugas) ──────────────────────────────

    def validasi_nama(self):
        if not self.nama_lengkap or len(self.nama_lengkap.strip()) < 3:
            return False, "Nama tidak boleh kosong dan minimal 3 karakter."
        return True, ""

    def validasi_nim(self):
        if not self.nim.isdigit() or len(self.nim) != 10:
            return False, "NIM harus berupa angka dan tepat 10 digit."
        return True, ""

    def validasi_email(self):
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(pattern, self.email):
            return False, "Format email tidak valid."
        return True, ""

    def validasi(self):
        errors = []
        for check in [self.validasi_nama, self.validasi_nim, self.validasi_email]:
            ok, msg = check()
            if not ok:
                errors.append(msg)
        return len(errors) == 0, errors

    @staticmethod
    def cek_nim(nim, exclude_id=None):
        q = Mahasiswa.query.filter_by(nim=nim)
        if exclude_id:
            q = q.filter(Mahasiswa.id != exclude_id)
        return q.first() is not None

    def tampilkan_info(self):
        hobi_list = [h.nama for h in self.hobi] if self.hobi else []
        return {
            "NIM"          : self.nim,
            "Nama"         : self.nama_lengkap,
            "Email"        : self.email,
            "Status"       : self.status,
            "Hobi"         : ", ".join(hobi_list) or "-",
            "Jurusan"      : self.pendaftaran[-1].jurusan.nama if self.pendaftaran else "-",
            "Terdaftar"    : self.created_at.strftime("%d %B %Y"),
        }

    def __repr__(self):
        return f"<Mahasiswa {self.nim} — {self.nama_lengkap}>"


# ── Model: Biodata ───────────────────────────────────────────────────────────
class Biodata(db.Model):
    __tablename__ = "biodata"

    id             = db.Column(db.Integer, primary_key=True)
    mahasiswa_id   = db.Column(db.Integer, db.ForeignKey("mahasiswa.id"), unique=True, nullable=False)
    jenis_kelamin  = db.Column(db.String(10), nullable=False)
    tanggal_lahir  = db.Column(db.Date)
    tempat_lahir   = db.Column(db.String(100))
    alamat         = db.Column(db.Text, nullable=False)
    no_telp        = db.Column(db.String(20))
    foto_url       = db.Column(db.String(200), default="default.png")

    def validasi_alamat(self):
        if not self.alamat or len(self.alamat.strip()) < 10:
            return False, "Alamat minimal 10 karakter."
        return True, ""

    def __repr__(self):
        return f"<Biodata mahasiswa_id={self.mahasiswa_id}>"


# ── Model: Pendaftaran ───────────────────────────────────────────────────────
class Pendaftaran(db.Model):
    __tablename__ = "pendaftaran"

    id               = db.Column(db.Integer, primary_key=True)
    mahasiswa_id     = db.Column(db.Integer, db.ForeignKey("mahasiswa.id"), nullable=False)
    jurusan_id       = db.Column(db.Integer, db.ForeignKey("jurusan.id"),   nullable=False)
    no_pendaftaran   = db.Column(db.String(20), unique=True, nullable=False)
    status           = db.Column(db.String(20), default="menunggu")  # menunggu|diterima|ditolak
    tanggal_daftar   = db.Column(db.DateTime, default=datetime.utcnow)
    catatan          = db.Column(db.Text)

    @staticmethod
    def generate_no_pendaftaran():
        import random, string
        tahun  = datetime.utcnow().strftime("%Y")
        acak   = "".join(random.choices(string.digits, k=6))
        return f"PMB-{tahun}-{acak}"

    def __repr__(self):
        return f"<Pendaftaran {self.no_pendaftaran}>"
