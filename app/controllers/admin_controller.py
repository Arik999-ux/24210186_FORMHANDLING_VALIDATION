"""
Admin Controller — Dashboard, Kelola Mahasiswa, Jurusan, Status Pendaftaran
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import User, Mahasiswa, Jurusan, Pendaftaran, Hobi
import csv, io
from datetime import datetime

admin_bp = Blueprint("admin", __name__)


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin():
            flash("Akses ditolak. Halaman khusus admin.", "error")
            return redirect(url_for("main.index"))
        return f(*args, **kwargs)
    return decorated


# ── Dashboard ────────────────────────────────────────────────────────────────
@admin_bp.route("/")
@admin_required
def dashboard():
    stats = {
        "total_mahasiswa" : Mahasiswa.query.count(),
        "total_jurusan"   : Jurusan.query.count(),
        "menunggu"        : Pendaftaran.query.filter_by(status="menunggu").count(),
        "diterima"        : Pendaftaran.query.filter_by(status="diterima").count(),
        "ditolak"         : Pendaftaran.query.filter_by(status="ditolak").count(),
    }
    # Data per jurusan untuk chart
    jurusan_data = []
    for j in Jurusan.query.all():
        jurusan_data.append({
            "nama"    : j.nama,
            "total"   : j.jumlah_pendaftar(),
            "kuota"   : j.kuota,
            "sisa"    : j.sisa_kuota(),
        })

    pendaftaran_terbaru = Pendaftaran.query.order_by(
        Pendaftaran.tanggal_daftar.desc()).limit(8).all()

    return render_template("admin/dashboard.html",
                           stats=stats,
                           jurusan_data=jurusan_data,
                           pendaftaran_terbaru=pendaftaran_terbaru)


# ── Daftar Mahasiswa ─────────────────────────────────────────────────────────
@admin_bp.route("/mahasiswa")
@admin_required
def mahasiswa_list():
    q      = request.args.get("q", "").strip()
    jurusan_filter = request.args.get("jurusan", "")
    page   = request.args.get("page", 1, type=int)

    query = Mahasiswa.query

    if q:
        query = query.filter(
            db.or_(
                Mahasiswa.nama_lengkap.ilike(f"%{q}%"),
                Mahasiswa.nim.ilike(f"%{q}%"),
                Mahasiswa.email.ilike(f"%{q}%"),
            )
        )

    mahasiswa_paged = query.order_by(Mahasiswa.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False)

    jurusan_list = Jurusan.query.all()
    return render_template("admin/mahasiswa_list.html",
                           mahasiswa_paged=mahasiswa_paged,
                           jurusan_list=jurusan_list,
                           q=q)


# ── Detail Mahasiswa ─────────────────────────────────────────────────────────
@admin_bp.route("/mahasiswa/<int:mhs_id>")
@admin_required
def mahasiswa_detail(mhs_id):
    mhs = Mahasiswa.query.get_or_404(mhs_id)
    return render_template("admin/mahasiswa_detail.html", mhs=mhs)


# ── Update Status Pendaftaran ────────────────────────────────────────────────
@admin_bp.route("/pendaftaran/<int:pdft_id>/status", methods=["POST"])
@admin_required
def update_status(pdft_id):
    pdft   = Pendaftaran.query.get_or_404(pdft_id)
    status = request.form.get("status", "")
    if status in ["menunggu", "diterima", "ditolak"]:
        pdft.status  = status
        pdft.catatan = request.form.get("catatan", "")
        db.session.commit()
        flash(f"Status pendaftaran {pdft.no_pendaftaran} diubah ke '{status}'.", "success")
    else:
        flash("Status tidak valid.", "error")
    return redirect(request.referrer or url_for("admin.dashboard"))


# ── Kelola Jurusan ───────────────────────────────────────────────────────────
@admin_bp.route("/jurusan")
@admin_required
def jurusan_list():
    jurusan = Jurusan.query.order_by(Jurusan.nama).all()
    return render_template("admin/jurusan_list.html", jurusan=jurusan)


@admin_bp.route("/jurusan/tambah", methods=["GET", "POST"])
@admin_required
def jurusan_tambah():
    if request.method == "POST":
        kode     = request.form.get("kode", "").strip().upper()
        nama     = request.form.get("nama", "").strip()
        fakultas = request.form.get("fakultas", "").strip()
        kuota    = int(request.form.get("kuota", 100))

        if Jurusan.query.filter_by(kode=kode).first():
            flash("Kode jurusan sudah ada.", "error")
        else:
            j = Jurusan(kode=kode, nama=nama, fakultas=fakultas, kuota=kuota)
            db.session.add(j)
            db.session.commit()
            flash(f"Jurusan {nama} berhasil ditambahkan.", "success")
            return redirect(url_for("admin.jurusan_list"))

    return render_template("admin/jurusan_form.html", jurusan=None)


@admin_bp.route("/jurusan/<int:jid>/edit", methods=["GET", "POST"])
@admin_required
def jurusan_edit(jid):
    j = Jurusan.query.get_or_404(jid)
    if request.method == "POST":
        j.nama     = request.form.get("nama", "").strip()
        j.fakultas = request.form.get("fakultas", "").strip()
        j.kuota    = int(request.form.get("kuota", 100))
        j.aktif    = request.form.get("aktif") == "on"
        db.session.commit()
        flash(f"Jurusan {j.nama} diperbarui.", "success")
        return redirect(url_for("admin.jurusan_list"))
    return render_template("admin/jurusan_form.html", jurusan=j)


# ── Export CSV ───────────────────────────────────────────────────────────────
@admin_bp.route("/export/csv")
@admin_required
def export_csv():
    output  = io.StringIO()
    writer  = csv.writer(output)
    writer.writerow(["No", "NIM", "Nama", "Email", "Jurusan", "Jenis Kelamin",
                     "Alamat", "No Telp", "Status", "Tgl Daftar"])

    for i, mhs in enumerate(Mahasiswa.query.order_by(Mahasiswa.created_at).all(), 1):
        jurusan = mhs.pendaftaran[-1].jurusan.nama if mhs.pendaftaran else "-"
        bio     = mhs.biodata
        status  = mhs.pendaftaran[-1].status if mhs.pendaftaran else "-"
        writer.writerow([
            i, mhs.nim, mhs.nama_lengkap, mhs.email, jurusan,
            bio.jenis_kelamin if bio else "-",
            bio.alamat        if bio else "-",
            bio.no_telp       if bio else "-",
            status,
            mhs.created_at.strftime("%Y-%m-%d"),
        ])

    output.seek(0)
    tgl = datetime.now().strftime("%Y%m%d_%H%M")
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=mahasiswa_{tgl}.csv"}
    )
