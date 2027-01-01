"""Agenda Maba Web. Jalankan dengan python app.py."""
import os
import re
import sys
import secrets
import sqlite3
from datetime import timedelta
from pathlib import Path

from flask import Flask, g, jsonify, render_template, request, session
from werkzeug.security import generate_password_hash, check_password_hash
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agenda_maba import HARI
from web.model import AgendaWeb

SKEMA = """
CREATE TABLE IF NOT EXISTS akun (
 id INTEGER PRIMARY KEY AUTOINCREMENT, nama TEXT NOT NULL,
 pengguna TEXT COLLATE NOCASE UNIQUE, sandi TEXT, dibuat TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS jadwal (
 id INTEGER PRIMARY KEY AUTOINCREMENT, pemilik INTEGER NOT NULL REFERENCES akun(id) ON DELETE CASCADE,
 mk TEXT NOT NULL, hari TEXT NOT NULL, mulai TEXT NOT NULL, akhir TEXT NOT NULL, ruang TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tugas (
 id INTEGER PRIMARY KEY AUTOINCREMENT, pemilik INTEGER NOT NULL REFERENCES akun(id) ON DELETE CASCADE,
 mk TEXT NOT NULL, judul TEXT NOT NULL, tenggat TEXT NOT NULL, selesai INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_kelas ON jadwal(pemilik,hari);
CREATE INDEX IF NOT EXISTS idx_tugas ON tugas(pemilik,tenggat);
"""


def lokasi_data(folder=None):
    if folder is not None:
        path = Path(folder)
        path.mkdir(exist_ok=True, parents=True)
        return path

    # Railway memasang volume saat aplikasi berjalan, bukan saat image dibuat.
    mount = os.environ.get("RAILWAY_VOLUME_MOUNT_PATH")
    if mount:
        path = Path(mount)
        if not path.is_absolute() or not path.is_dir():
            raise RuntimeError("Lokasi Railway Volume tidak tersedia. Periksa mount path di Railway.")
        return path
    if (os.environ.get("AGENDA_REQUIRE_VOLUME") == "1" or os.environ.get("RAILWAY_SERVICE_ID")
            or os.environ.get("RAILWAY_PROJECT_ID")):
        raise RuntimeError("Pasang Railway Volume di /data sebelum menjalankan Agenda Maba.")
    path = Path(__file__).resolve().parent / "instance"
    path.mkdir(exist_ok=True, parents=True)
    return path


def create_app(folder=None):
    root = lokasi_data(folder)
    key = root / "secret.key"
    path = root / "agenda.sqlite3"
    # Volume yang sudah dipakai tidak boleh diam-diam memulai agenda kosong.
    if folder is None and os.environ.get("RAILWAY_VOLUME_MOUNT_PATH") and key.exists():
        if not path.is_file() or path.stat().st_size == 0:
            raise RuntimeError("Database agenda hilang atau kosong. Periksa volume dan pulihkan cadangan.")
    database_uri = path.resolve().as_uri() + "?mode=rw"
    db = sqlite3.connect(path)
    try:
        db.executescript(SKEMA)
    finally:
        db.close()

    if not key.exists():
        with key.open("xb") as f:
            f.write(secrets.token_bytes(32))
    secret = key.read_bytes()
    if len(secret) != 32:
        raise RuntimeError("Kunci sesi tidak valid. Periksa secret.key pada penyimpanan agenda.")
    app = Flask(__name__)
    app.config.update(SECRET_KEY=secret, SESSION_COOKIE_NAME="agenda_maba_web",
                      SESSION_COOKIE_SECURE=bool(os.environ.get("RAILWAY_SERVICE_ID")),
                      SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      MAX_CONTENT_LENGTH=16_384, PERMANENT_SESSION_LIFETIME=timedelta(days=30))
    @app.before_request
    def connect():
        if request.path.startswith("/api/"):
            if request.headers.get("X-Agenda") != "1" or not request.is_json:
                return jsonify(error="Permintaan tidak valid."), 403
            if not isinstance(request.get_json(silent=True), dict):
                return jsonify(error="Data tidak valid."), 400
        elif request.path not in ("/", "/healthz"):
            return
        # Jangan membuat basis data kosong jika berkas hilang saat server aktif.
        g.db = sqlite3.connect(database_uri, uri=True, timeout=5)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
        if request.path == "/healthz":
            return
        g.user = current()
        if not g.user:
            if session:
                session.clear()
            if request.endpoint in ("buka", "edit"):
                return jsonify(error="Silakan masuk untuk mengakses agenda."), 401

    @app.teardown_request
    def close(error):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.after_request
    def headers(response):
        response.headers["Content-Security-Policy"] = ("default-src 'self'; style-src 'self' 'unsafe-inline'; "
            "object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'")
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        if request.path in ("/", "/healthz") or request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(ValueError)
    def invalid(error):
        return jsonify(error=str(error)), 400

    @app.errorhandler(sqlite3.Error)
    def database_error(error):
        return jsonify(error="Penyimpanan sedang bermasalah. Coba lagi sebentar."), 503

    @app.get("/")
    def index():
        return render_template("index.html", user=g.user)

    @app.get("/healthz")
    def health():
        for tabel in ("akun", "jadwal", "tugas"):
            g.db.execute(f"SELECT 1 FROM {tabel} LIMIT 1").fetchone()
        return jsonify(status="ok")

    def current():
        # Sesi lama tanpa akun terdaftar tidak boleh mengakses agenda.
        if "uid" not in session:
            return None
        return g.db.execute(
            "SELECT id,nama,pengguna FROM akun WHERE id=? AND pengguna IS NOT NULL AND sandi IS NOT NULL",
            (session["uid"],)
        ).fetchone()

    def hasil():
        u = g.user
        agenda = AgendaWeb(g.db, u["id"])
        return jsonify(nama=u["nama"], pengguna=u["pengguna"], hari=HARI,
                       jadwal=agenda.daftar("jadwal"), tugas=agenda.daftar("tugas"))

    @app.post("/api/agenda")
    def buka():
        return hasil()

    @app.post("/api/<any(daftar,masuk,keluar):aksi>")
    def akun(aksi):
        if aksi == "keluar":
            session.clear()
            return jsonify(ok=True)
        data = request.json
        nama, user, sandi = (data.get(k, "") for k in ("nama","pengguna","sandi"))
        if not all(isinstance(x,str) for x in (nama,user,sandi)):
            raise ValueError("Periksa kembali data akun.")
        nama, user = nama.strip(), user.strip().lower()
        if not re.fullmatch(r"[a-z0-9._-]{3,32}",user):
            raise ValueError("Gunakan 3–32 huruf, angka, titik, garis bawah, atau tanda hubung.")
        if not 8 <= len(sandi) <= 128:
            raise ValueError("Kata sandi harus terdiri dari 8–128 karakter.")
        if aksi == "daftar":
            if data.get("ulang") != sandi:
                raise ValueError("Konfirmasi password belum sama.")
            if not 1 <= len(nama) <= 45:
                raise ValueError("Isi nama dengan maksimal 45 karakter.")
            try:
                with g.db:
                    uid = g.db.execute("INSERT INTO akun(nama,pengguna,sandi) VALUES (?,?,?)",
                        (nama, user, generate_password_hash(sandi))).lastrowid
            except sqlite3.IntegrityError:
                raise ValueError("Nama pengguna sudah dipakai. Pilih nama lain.") from None
        else:
            u = g.db.execute("SELECT id,sandi FROM akun WHERE pengguna=?", (user,)).fetchone()
            if not u or not check_password_hash(u["sandi"], sandi):
                raise ValueError("Nama pengguna atau kata sandi salah.")
            uid = u["id"]
        session.clear()
        session["uid"] = uid
        g.user = current()
        return hasil()

    @app.post("/api/<any(jadwal,tugas):jenis>")
    @app.route("/api/<any(jadwal,tugas):jenis>/<int:nomor>", methods=["PUT","DELETE"])
    def edit(jenis, nomor=None):
        with g.db:
            AgendaWeb(g.db, g.user["id"]).ubah(jenis, nomor, None if request.method=="DELETE" else request.json)
        return hasil()

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ.get("AGENDA_PORT", "5050")), debug=False)
