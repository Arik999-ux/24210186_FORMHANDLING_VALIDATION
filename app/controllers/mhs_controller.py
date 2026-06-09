"""
Mahasiswa Controller — Dashboard, Profil, Status Pendaftaran
"""
import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import Mahasiswa, Biodata, Pendaftaran, Hobi, Jurusan

mhs_bp = Blueprint("mahasiswa", __name__)


def allowed_file(filename):
    return "." in filename and \
           filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_EXTENSIONS"]


@mhs_bp.route("/dashboard")
@login_required
def dashboard():
    mhs = Mahasiswa.query.filter_by(user_id=current_user.id).first_or_404()
    pendaftaran = Pendaftaran.query.filter_by(mahasiswa_id=mhs.id).order_by(
        Pendaftaran.tanggal_daftar.desc()).all()
    return render_template("mahasiswa/dashboard.html", mhs=mhs, pendaftaran=pendaftaran)


@mhs_bp.route("/profil", methods=["GET", "POST"])
@login_required
def profil():
    mhs = Mahasiswa.query.filter_by(user_id=current_user.id).first_or_404()
    bio = mhs.biodata
    hobi_semua = Hobi.query.order_by(Hobi.kategori).all()

    if request.method == "POST":
        # Update biodata
        bio.no_telp      = request.form.get("no_telp", "").strip()
        bio.tempat_lahir = request.form.get("tempat_lahir", "").strip()
        bio.alamat       = request.form.get("alamat", "").strip()

        tgl = request.form.get("tanggal_lahir", "")
        if tgl:
            from datetime import date
            try:
                bio.tanggal_lahir = date.fromisoformat(tgl)
            except ValueError:
                pass

        # Update hobi
        mhs.hobi.clear()
        for hid in request.form.getlist("hobi"):
            h = Hobi.query.get(int(hid))
            if h:
                mhs.hobi.append(h)

        # Upload foto
        if "foto" in request.files:
            f = request.files["foto"]
            if f and f.filename and allowed_file(f.filename):
                fname = secure_filename(f"{mhs.nim}_{f.filename}")
                upload_dir = current_app.config["UPLOAD_FOLDER"]
                os.makedirs(upload_dir, exist_ok=True)
                f.save(os.path.join(upload_dir, fname))
                bio.foto_url = fname

        try:
            db.session.commit()
            flash("Profil berhasil diperbarui.", "success")
        except Exception as ex:
            db.session.rollback()
            flash(f"Gagal menyimpan: {str(ex)}", "error")

        return redirect(url_for("mahasiswa.profil"))

    hobi_mhs_ids = [h.id for h in mhs.hobi]
    return render_template("mahasiswa/profil.html",
                           mhs=mhs, bio=bio,
                           hobi_semua=hobi_semua,
                           hobi_mhs_ids=hobi_mhs_ids)


@mhs_bp.route("/status")
@login_required
def status():
    mhs = Mahasiswa.query.filter_by(user_id=current_user.id).first_or_404()
    pendaftaran = Pendaftaran.query.filter_by(mahasiswa_id=mhs.id).order_by(
        Pendaftaran.tanggal_daftar.desc()).all()
    return render_template("mahasiswa/status.html", mhs=mhs, pendaftaran=pendaftaran)
