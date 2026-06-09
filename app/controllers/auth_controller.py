"""
Auth Controller — Login, Register, Logout
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db, bcrypt
from app.models import User, Mahasiswa, Biodata, Hobi, Jurusan, Pendaftaran
import re

auth_bp = Blueprint("auth", __name__)


def validasi_password(pw):
    if len(pw) < 8:
        return False, "Password minimal 8 karakter."
    return True, ""


def validasi_email(email):
    if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
        return False, "Format email tidak valid."
    return True, ""


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("mahasiswa.dashboard"))

    jurusan_list = Jurusan.query.filter_by(aktif=True).all()
    hobi_list    = Hobi.query.order_by(Hobi.kategori).all()

    if request.method == "POST":
        # Ambil semua data form
        nama          = request.form.get("nama", "").strip()
        nim           = request.form.get("nim", "").strip()
        email         = request.form.get("email", "").strip().lower()
        password      = request.form.get("password", "")
        jurusan_id    = request.form.get("jurusan_id", "")
        jenis_kelamin = request.form.get("jenis_kelamin", "")
        hobi_ids      = request.form.getlist("hobi")
        alamat        = request.form.get("alamat", "").strip()
        tempat_lahir  = request.form.get("tempat_lahir", "").strip()
        tanggal_lahir = request.form.get("tanggal_lahir", "")
        no_telp       = request.form.get("no_telp", "").strip()

        errors = []

        # Validasi nama
        if not nama or len(nama) < 3:
            errors.append("Nama tidak boleh kosong dan minimal 3 karakter.")

        # Validasi NIM
        if not nim.isdigit() or len(nim) != 10:
            errors.append("NIM harus berupa angka dan tepat 10 digit.")

        # Cek NIM unik
        if Mahasiswa.query.filter_by(nim=nim).first():
            errors.append(f"NIM {nim} sudah terdaftar! Mahasiswa tidak boleh didaftarkan kembali.")

        # Validasi email
        ok, msg = validasi_email(email)
        if not ok:
            errors.append(msg)

        # Cek email unik
        if User.query.filter_by(email=email).first():
            errors.append("Email sudah digunakan. Gunakan email lain.")

        # Validasi password
        ok, msg = validasi_password(password)
        if not ok:
            errors.append(msg)

        # Validasi jurusan
        if not jurusan_id:
            errors.append("Jurusan wajib dipilih.")

        # Validasi jenis kelamin
        if jenis_kelamin not in ["Laki-laki", "Perempuan"]:
            errors.append("Jenis kelamin wajib dipilih.")

        # Validasi alamat
        if not alamat or len(alamat) < 10:
            errors.append("Alamat minimal 10 karakter.")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("auth/register.html",
                                   form_data=request.form,
                                   jurusan_list=jurusan_list,
                                   hobi_list=hobi_list)

        # Simpan ke database
        try:
            # 1. Buat User
            user = User(username=nim, email=email, role="mahasiswa")
            user.set_password(password)
            db.session.add(user)
            db.session.flush()  # dapatkan user.id

            # 2. Buat Mahasiswa
            mhs = Mahasiswa(
                user_id      = user.id,
                nim          = nim,
                nama_lengkap = nama,
                email        = email,
            )
            db.session.add(mhs)
            db.session.flush()

            # 3. Biodata
            from datetime import date
            tgl = None
            if tanggal_lahir:
                try:
                    tgl = date.fromisoformat(tanggal_lahir)
                except ValueError:
                    tgl = None

            bio = Biodata(
                mahasiswa_id  = mhs.id,
                jenis_kelamin = jenis_kelamin,
                tanggal_lahir = tgl,
                tempat_lahir  = tempat_lahir,
                alamat        = alamat,
                no_telp       = no_telp,
            )
            db.session.add(bio)

            # 4. Hobi (many-to-many)
            for hid in hobi_ids:
                h = Hobi.query.get(int(hid))
                if h:
                    mhs.hobi.append(h)

            # 5. Pendaftaran
            jurusan = Jurusan.query.get(int(jurusan_id))
            if jurusan:
                pdft = Pendaftaran(
                    mahasiswa_id   = mhs.id,
                    jurusan_id     = jurusan.id,
                    no_pendaftaran = Pendaftaran.generate_no_pendaftaran(),
                    status         = "menunggu",
                )
                db.session.add(pdft)

            db.session.commit()
            flash(f"Registrasi berhasil! Selamat datang, {nama}. Silakan login.", "success")
            return redirect(url_for("auth.login"))

        except Exception as ex:
            db.session.rollback()
            flash(f"Terjadi kesalahan sistem: {str(ex)}", "error")
            return render_template("auth/register.html",
                                   form_data=request.form,
                                   jurusan_list=jurusan_list,
                                   hobi_list=hobi_list)

    return render_template("auth/register.html",
                           form_data={},
                           jurusan_list=jurusan_list,
                           hobi_list=hobi_list)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash("Email atau password salah.", "error")
            return render_template("auth/login.html", email=email)

        if not user.aktif:
            flash("Akun kamu dinonaktifkan. Hubungi admin.", "error")
            return render_template("auth/login.html", email=email)

        login_user(user, remember=remember)
        flash(f"Selamat datang kembali, {user.username}!", "success")

        next_page = request.args.get("next")
        if user.is_admin():
            return redirect(next_page or url_for("admin.dashboard"))
        return redirect(next_page or url_for("mahasiswa.dashboard"))

    return render_template("auth/login.html", email="")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Kamu berhasil logout.", "info")
    return redirect(url_for("auth.login"))
