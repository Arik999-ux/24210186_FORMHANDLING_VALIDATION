"""
Main Controller — halaman publik
"""
from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user
from app.models import Jurusan, Mahasiswa, Pendaftaran

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("mahasiswa.dashboard"))
    stats = {
        "total_mahasiswa" : Mahasiswa.query.count(),
        "total_jurusan"   : Jurusan.query.filter_by(aktif=True).count(),
        "total_diterima"  : Pendaftaran.query.filter_by(status="diterima").count(),
    }
    jurusan_list = Jurusan.query.filter_by(aktif=True).all()
    return render_template("main/landing.html", stats=stats, jurusan_list=jurusan_list)
