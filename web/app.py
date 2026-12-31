"""Agenda Maba Web. Jalankan dengan python app.py."""
import os
import re
import sys
import secrets
import sqlite3
from datetime import date, timedelta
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


def contoh(db, uid, hari_ini):
    hari = hari_ini.weekday()
    pbo = "Pemrograman Berorientasi Objek"
    data = [(0,pbo,"08:00","09:40","A-201"), (0,"Basis Data","10:00","11:40","Lab Komputer 2"),
            (0,"Jaringan Komputer","13:00","14:40","B-302"), (1,"Kalkulus","09:00","10:40","A-104"),
            (1,"Bahasa Inggris","13:00","14:40","C-210"), (4,"Sistem Operasi","08:00","09:40","Lab Komputer 1"),
            (5,"Interaksi Manusia dan Komputer","10:00","11:40","B-203"), (6,"Struktur Data","08:00","09:40","Lab Komputer 3")]
    db.executemany("INSERT INTO jadwal(pemilik,mk,hari,mulai,akhir,ruang) VALUES (?,?,?,?,?,?)",
                   [(uid,mk,HARI[(hari+i)%7],a,b,r) for i,mk,a,b,r in data])
    tugas = [("Laporan proyek kelompok",pbo,0,0),("Latihan integral","Kalkulus",1,0),
             ("Diagram relasi entitas","Basis Data",3,0),("Simulasi topologi jaringan","Jaringan Komputer",5,0),
             ("Rangkuman proses dan thread","Sistem Operasi",-1,1),("Desain halaman masuk","Interaksi Manusia dan Komputer",0,1)]
    db.executemany("INSERT INTO tugas(pemilik,judul,mk,tenggat,selesai) VALUES (?,?,?,?,?)",
                   [(uid,j,mk,(hari_ini+timedelta(days=i)).isoformat(),s) for j,mk,i,s in tugas])


def create_app(folder=None):
    root = Path(folder) if folder else Path(__file__).resolve().parent / "instance"
    root.mkdir(exist_ok=True, parents=True)
    key = root / "secret.key"
    if not key.exists():
        with key.open("xb") as f:
            f.write(secrets.token_bytes(32))
    app = Flask(__name__)
    app.config.update(SECRET_KEY=key.read_bytes(), SESSION_COOKIE_NAME="agenda_maba_web",
                      SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      MAX_CONTENT_LENGTH=16_384, PERMANENT_SESSION_LIFETIME=timedelta(days=30))
    path = root / "agenda.sqlite3"
    db = sqlite3.connect(path)
    try:
        db.executescript(SKEMA)
    finally:
        db.close()

    @app.before_request
    def connect():
        if request.path.startswith("/api/"):
            if request.headers.get("X-Agenda") != "1" or not request.is_json:
                return jsonify(error="Permintaan tidak valid."), 403
            if not isinstance(request.get_json(silent=True), dict):
                return jsonify(error="Data tidak valid."), 400
            g.db = sqlite3.connect(path, timeout=5)
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys=ON")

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
        if request.path.startswith("/api/"):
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
        return render_template("index.html")

    def current():
        return g.db.execute("SELECT id,nama,pengguna FROM akun WHERE id=?", (session.get("uid"),)).fetchone()

    def hasil():
        u = current()
        agenda = AgendaWeb(g.db, u["id"])
        return jsonify(nama=u["nama"], pengguna=u["pengguna"], hari=HARI,
                       jadwal=agenda.daftar("jadwal"), tugas=agenda.daftar("tugas"))

    @app.post("/api/agenda")
    def buka():
        if not current():
            # Setiap profil browser mendapat ruang contoh terpisah.
            guest = g.db.execute("SELECT id FROM akun WHERE id=? AND pengguna IS NULL",
                                 (session.get("demo"),)).fetchone()
            with g.db:
                if guest:
                    uid = guest["id"]
                else:
                    uid = g.db.execute("INSERT INTO akun(nama) VALUES ('Raka')").lastrowid
                    contoh(g.db, uid, date.today())
            session.clear()
            session.permanent = True
            session["uid"] = session["demo"] = uid
        return hasil()

    @app.post("/api/<any(daftar,masuk,keluar):aksi>")
    def akun(aksi):
        demo = session.get("demo")
        if aksi == "keluar":
            session.clear()
            session["demo"] = demo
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
        session["demo"] = demo
        session["uid"] = uid
        return hasil()

    @app.post("/api/<any(jadwal,tugas):jenis>")
    @app.route("/api/<any(jadwal,tugas):jenis>/<int:nomor>", methods=["PUT","DELETE"])
    def edit(jenis, nomor=None):
        user = current()
        if not user:
            return jsonify(error="Sesi berakhir. Muat ulang untuk masuk lagi."), 401
        with g.db:
            AgendaWeb(g.db, user["id"]).ubah(jenis, nomor, None if request.method=="DELETE" else request.json)
        return hasil()

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ.get("AGENDA_PORT", "5050")), debug=False)
