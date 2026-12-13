# ============================================================
#  WareTwin - Backend API (Flask + SQLite)
#  Jalankan dengan:  python app.py
# ============================================================
import sqlite3
from datetime import datetime

from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # supaya dashboard web bisa mengambil data dari API ini
DB = "waretwin.db"


# ---------- Database ----------
def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def buat_tabel():
    with db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS zona (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL,
                deskripsi TEXT
            );
            CREATE TABLE IF NOT EXISTS data_sensor (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                zona_id INTEGER NOT NULL,
                suhu REAL NOT NULL,
                asap REAL NOT NULL,
                waktu TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS alarm (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                zona_id INTEGER NOT NULL,
                jenis TEXT NOT NULL,
                nilai REAL NOT NULL,
                status TEXT NOT NULL,
                waktu TEXT NOT NULL
            );
        """)
        # isi data zona awal kalau masih kosong
        jumlah = conn.execute("SELECT COUNT(*) FROM zona").fetchone()[0]
        if jumlah == 0:
            conn.executemany(
                "INSERT INTO zona (nama, deskripsi) VALUES (?, ?)",
                [
                    ("Zona A", "Rak barang umum"),
                    ("Zona B", "Area bongkar muat"),
                    ("Zona C", "Rak bahan mudah terbakar"),
                    ("Zona D", "Ruang penyimpanan dingin"),
                ],
            )


# ---------- Aturan status ----------
def tentukan_status(suhu, asap):
    if suhu > 45 or asap > 600:
        return "BAHAYA"
    if suhu >= 35 or asap >= 300:
        return "WASPADA"
    return "AMAN"


def sekarang():
    return datetime.now().isoformat(timespec="seconds")


# ---------- API ----------
@app.route("/")
def beranda():
    return jsonify({"pesan": "WareTwin API aktif", "endpoint": [
        "POST /api/sensor", "GET /api/zona/terbaru",
        "GET /api/zona/<id>/riwayat", "GET /api/alarm"]})


# 1) Sensor mengirim data baru
@app.route("/api/sensor", methods=["POST"])
def terima_data():
    d = request.get_json(silent=True)
    if not d or not all(k in d for k in ("zona_id", "suhu", "asap")):
        return jsonify({"error": "zona_id, suhu, dan asap wajib diisi"}), 400
    try:
        zona_id, suhu, asap = int(d["zona_id"]), float(d["suhu"]), float(d["asap"])
    except (TypeError, ValueError):
        return jsonify({"error": "nilai harus berupa angka"}), 400

    with db() as conn:
        if not conn.execute("SELECT 1 FROM zona WHERE id = ?", (zona_id,)).fetchone():
            return jsonify({"error": "zona tidak ditemukan"}), 404
        conn.execute(
            "INSERT INTO data_sensor (zona_id, suhu, asap, waktu) VALUES (?, ?, ?, ?)",
            (zona_id, suhu, asap, sekarang()),
        )
        status = tentukan_status(suhu, asap)
        if status == "BAHAYA":
            jenis = "Suhu" if suhu > 45 else "Asap"
            nilai = suhu if suhu > 45 else asap
            conn.execute(
                "INSERT INTO alarm (zona_id, jenis, nilai, status, waktu) VALUES (?, ?, ?, ?, ?)",
                (zona_id, jenis, nilai, status, sekarang()),
            )
    return jsonify({"pesan": "data tersimpan", "status": status}), 201


# 2) Kondisi terbaru tiap zona (ini yang jadi "kembaran digital")
@app.route("/api/zona/terbaru", methods=["GET"])
def zona_terbaru():
    with db() as conn:
        rows = conn.execute("""
            SELECT z.id, z.nama, z.deskripsi, s.suhu, s.asap, s.waktu
            FROM zona z
            LEFT JOIN data_sensor s ON s.id = (
                SELECT MAX(id) FROM data_sensor WHERE zona_id = z.id
            )
            ORDER BY z.id
        """).fetchall()
    hasil = []
    for r in rows:
        item = dict(r)
        item["status"] = tentukan_status(r["suhu"], r["asap"]) if r["suhu"] is not None else "BELUM ADA DATA"
        hasil.append(item)
    return jsonify(hasil)


# 3) Riwayat data satu zona
@app.route("/api/zona/<int:zona_id>/riwayat", methods=["GET"])
def riwayat(zona_id):
    limit = request.args.get("limit", 50, type=int)
    with db() as conn:
        rows = conn.execute(
            "SELECT * FROM data_sensor WHERE zona_id = ? ORDER BY id DESC LIMIT ?",
            (zona_id, limit),
        ).fetchall()
    return jsonify([dict(r) for r in rows])


# 4) Daftar alarm
@app.route("/api/alarm", methods=["GET"])
def daftar_alarm():
    with db() as conn:
        rows = conn.execute("""
            SELECT a.id, z.nama AS zona, a.jenis, a.nilai, a.status, a.waktu
            FROM alarm a JOIN zona z ON z.id = a.zona_id
            ORDER BY a.id DESC LIMIT 50
        """).fetchall()
    return jsonify([dict(r) for r in rows])


if __name__ == "__main__":
    buat_tabel()
    app.run(debug=True)
