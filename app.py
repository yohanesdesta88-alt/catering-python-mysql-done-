import os
import re
from datetime import date
from functools import wraps

import mysql.connector
from mysql.connector import Error
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "ganti-secret-key-untuk-produksi")
csrf = CSRFProtect(app)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "db_catering_dan_acara_pernikahan"),
    "charset": "utf8mb4",
    "use_unicode": True,
}

TABLES = [
    "akun_pengguna", "klien", "vendor_rekanan", "menu_makanan",
    "paket_catering", "detail_paket", "pesanan_acara",
    "detail_menu", "pembayaran", "jadwal_pengiriman"
]

def db():
    return mysql.connector.connect(**DB_CONFIG)

def query(sql, params=(), one=False, commit=False):
    conn = db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        if commit:
            conn.commit()
            return cur.lastrowid
        return cur.fetchone() if one else cur.fetchall()
    finally:
        cur.close()
        conn.close()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user"):
            flash("Silakan masuk atau daftar terlebih dahulu untuk melanjutkan pemesanan.", "warning")
            return redirect(url_for("login", next=request.full_path))
        return fn(*args, **kwargs)
    return wrapper

def roles_required(*roles):
    def deco(fn):
        @wraps(fn)
        @login_required
        def wrapper(*args, **kwargs):
            if session["user"]["role"] not in roles:
                abort(403)
            return fn(*args, **kwargs)
        return wrapper
    return deco

def current_profile(table, user_id, id_col):
    return query(f"SELECT * FROM `{table}` WHERE id_user=%s LIMIT 1", (user_id,), one=True)

def schema_columns(table):
    if table not in TABLES:
        abort(404)
    return query("""
        SELECT COLUMN_NAME AS name, DATA_TYPE AS data_type,
               COLUMN_TYPE AS column_type, IS_NULLABLE AS nullable,
               COLUMN_KEY AS column_key, EXTRA AS extra,
               COLUMN_DEFAULT AS default_value
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s
        ORDER BY ORDINAL_POSITION
    """, (DB_CONFIG["database"], table))

def primary_key(table):
    cols = schema_columns(table)
    for col in cols:
        if col["column_key"] == "PRI":
            return col["name"]
    abort(500)

def foreign_keys(table):
    return query("""
        SELECT COLUMN_NAME AS column_name, REFERENCED_TABLE_NAME AS ref_table,
               REFERENCED_COLUMN_NAME AS ref_column
        FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s
          AND REFERENCED_TABLE_NAME IS NOT NULL
    """, (DB_CONFIG["database"], table))

def label_for(table, row):
    for key in ("nama_klien", "nama_vendor", "nama_menu", "nama_paket",
                "nama_acara", "username", "email", "metode_pembayaran"):
        if key in row and row[key]:
            return str(row[key])
    return " | ".join(str(v) for v in list(row.values())[:2])

def field_options(table, column):
    enums = re.findall(r"'((?:[^'\\\\]|\\\\.)*)'", column["column_type"]) if column["data_type"] == "enum" else []
    if enums:
        return {"kind": "enum", "options": enums}
    for fk in foreign_keys(table):
        if fk["column_name"] == column["name"]:
            ref_table, ref_col = fk["ref_table"], fk["ref_column"]
            rows = query(f"SELECT * FROM `{ref_table}` ORDER BY `{ref_col}` DESC LIMIT 500")
            return {"kind": "foreign", "options": [(r[ref_col], label_for(ref_table, r)) for r in rows]}
    dtype = column["data_type"]
    if dtype in ("text", "mediumtext", "longtext"):
        return {"kind": "textarea"}
    if dtype == "date":
        return {"kind": "date"}
    if dtype in ("datetime", "timestamp"):
        return {"kind": "datetime-local"}
    if dtype == "time":
        return {"kind": "time"}
    if dtype in ("int", "bigint", "smallint", "mediumint", "tinyint", "decimal", "float", "double"):
        return {"kind": "number"}
    if table == "akun_pengguna" and column["name"] == "password":
        return {"kind": "password"}
    return {"kind": "text"}

@app.context_processor
def inject_globals():
    return {"current_user": session.get("user"), "table_names": TABLES}

@app.route("/")
def index():
    # Beranda dan katalog dapat dilihat oleh semua pengunjung, termasuk yang belum login.
    packages = query("""SELECT p.*, v.nama_vendor FROM paket_catering p
        JOIN vendor_rekanan v ON v.id_vendor=p.id_vendor
        WHERE LOWER(TRIM(p.nama_paket)) <> 'paket custom'
        ORDER BY p.id_paket DESC LIMIT 6""")
    return render_template("home.html", packages=packages)

@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        role = request.form.get("role", "klien")
        name = request.form.get("nama", "").strip()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        address = request.form.get("alamat", "").strip()
        phone = request.form.get("telepon", "").strip()
        if role not in ("klien", "vendor") or not all([name, username, email, password, address, phone]) or len(password) < 6:
            flash("Lengkapi data dengan benar. Password minimal 6 karakter.", "danger")
            return render_template("register.html")
        conn = db()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO akun_pengguna(username,password,email,role) VALUES(%s,%s,%s,%s)",
                        (username, generate_password_hash(password), email, role))
            uid = cur.lastrowid
            if role == "klien":
                cur.execute("INSERT INTO klien(id_user,nama_klien,alamat,no_telepon) VALUES(%s,%s,%s,%s)",
                            (uid, name, address, phone))
            else:
                cur.execute("INSERT INTO vendor_rekanan(id_user,nama_vendor,jenis_vendor,alamat,no_telepon) VALUES(%s,%s,%s,%s,%s)",
                            (uid, name, "Catering dan acara", address, phone))
            conn.commit()
            flash("Pendaftaran berhasil. Silakan masuk.", "success")
            next_url = request.form.get("next", "")
            return redirect(url_for("login", next=next_url))
        except Error:
            conn.rollback()
            flash("Pendaftaran gagal. Username atau email mungkin sudah digunakan.", "danger")
        finally:
            cur.close()
            conn.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        identity = request.form.get("identity", "").strip()
        password = request.form.get("password", "")
        user = query("SELECT * FROM akun_pengguna WHERE username=%s OR email=%s LIMIT 1",
                     (identity, identity), one=True)
        valid = False
        if user:
            stored = user["password"]
            try:
                valid = check_password_hash(stored, password)
            except (ValueError, TypeError):
                valid = False
            # Compatibility for the sample SQL dump, whose passwords are plain text.
            if not valid and stored == password:
                valid = True
                query("UPDATE akun_pengguna SET password=%s WHERE id_user=%s",
                      (generate_password_hash(password), user["id_user"]), commit=True)
        if valid:
            session.clear()
            session["user"] = {"id_user": user["id_user"], "username": user["username"],
                               "email": user["email"], "role": user["role"]}
            flash("Berhasil masuk.", "success")
            next_url = request.form.get("next", "")
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(url_for("dashboard"))
        flash("Username/email atau password salah.", "danger")
    return render_template("login.html")

@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("Anda telah keluar.", "success")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    role = session["user"]["role"]
    counts = {}
    recent_orders = []
    if role == "admin":
        for t in TABLES:
            counts[t] = query(f"SELECT COUNT(*) AS n FROM `{t}`", one=True)["n"]
        recent_orders = query("""SELECT o.*, p.nama_paket, v.nama_vendor,
            k.nama_klien, k.no_telepon AS telepon_klien, k.alamat AS alamat_klien,
            a.email AS email_klien,
            (SELECT pay.status_pembayaran FROM pembayaran pay WHERE pay.id_pesanan=o.id_pesanan
             ORDER BY pay.id_pembayaran DESC LIMIT 1) AS status_pembayaran
            FROM pesanan_acara o JOIN paket_catering p ON p.id_paket=o.id_paket
            JOIN vendor_rekanan v ON v.id_vendor=o.id_vendor
            JOIN klien k ON k.id_klien=o.id_klien
            JOIN akun_pengguna a ON a.id_user=k.id_user
            ORDER BY o.id_pesanan DESC""")
    elif role == "vendor":
        profile = current_profile("vendor_rekanan", session["user"]["id_user"], "id_vendor")
        if not profile:
            abort(403)
        vid = profile["id_vendor"]
        counts = {
            "pesanan": query("SELECT COUNT(*) AS n FROM pesanan_acara WHERE id_vendor=%s", (vid,), one=True)["n"],
            "menunggu": query("SELECT COUNT(*) AS n FROM pesanan_acara WHERE id_vendor=%s AND status_pesanan='menunggu'", (vid,), one=True)["n"],
            "dikonfirmasi": query("SELECT COUNT(*) AS n FROM pesanan_acara WHERE id_vendor=%s AND status_pesanan='dikonfirmasi'", (vid,), one=True)["n"],
            "diproses": query("SELECT COUNT(*) AS n FROM pesanan_acara WHERE id_vendor=%s AND status_pesanan='diproses'", (vid,), one=True)["n"],
            "selesai": query("SELECT COUNT(*) AS n FROM pesanan_acara WHERE id_vendor=%s AND status_pesanan='selesai'", (vid,), one=True)["n"],
            "dibatalkan": query("SELECT COUNT(*) AS n FROM pesanan_acara WHERE id_vendor=%s AND status_pesanan='dibatalkan'", (vid,), one=True)["n"],
            "paket": query("SELECT COUNT(*) AS n FROM paket_catering WHERE id_vendor=%s", (vid,), one=True)["n"],
            "menu": query("SELECT COUNT(*) AS n FROM menu_makanan WHERE id_vendor=%s", (vid,), one=True)["n"],
        }
        recent_orders = query("""SELECT o.*, p.nama_paket, k.nama_klien,
            k.no_telepon AS telepon_klien, k.alamat AS alamat_klien,
            a.email AS email_klien,
            (SELECT pay.status_pembayaran FROM pembayaran pay WHERE pay.id_pesanan=o.id_pesanan
             ORDER BY pay.id_pembayaran DESC LIMIT 1) AS status_pembayaran,
            (SELECT COALESCE(SUM(pay.jumlah_pembayaran),0) FROM pembayaran pay
             WHERE pay.id_pesanan=o.id_pesanan AND pay.status_pembayaran='lunas') AS total_terbayar
            FROM pesanan_acara o JOIN paket_catering p ON p.id_paket=o.id_paket
            JOIN klien k ON k.id_klien=o.id_klien
            JOIN akun_pengguna a ON a.id_user=k.id_user
            WHERE o.id_vendor=%s ORDER BY o.id_pesanan DESC""", (vid,))
    elif role == "klien":
        profile = current_profile("klien", session["user"]["id_user"], "id_klien")
        if not profile:
            abort(403)
        counts = {
            "pesanan": query("SELECT COUNT(*) AS n FROM pesanan_acara WHERE id_klien=%s", (profile["id_klien"],), one=True)["n"],
            "menunggu": query("SELECT COUNT(*) AS n FROM pesanan_acara WHERE id_klien=%s AND status_pesanan='menunggu'", (profile["id_klien"],), one=True)["n"],
            "selesai": query("SELECT COUNT(*) AS n FROM pesanan_acara WHERE id_klien=%s AND status_pesanan='selesai'", (profile["id_klien"],), one=True)["n"],
        }
    return render_template("dashboard.html", counts=counts, recent_orders=recent_orders)

@app.route("/packages")
def packages():
    # Semua pengunjung boleh melihat paket dari seluruh vendor.
    rows = query("""SELECT p.*, v.nama_vendor, v.id_vendor
        FROM paket_catering p JOIN vendor_rekanan v ON v.id_vendor=p.id_vendor
        WHERE LOWER(TRIM(p.nama_paket)) <> 'paket custom'
        ORDER BY p.id_paket DESC""")
    components = query("""SELECT dp.id_paket, m.nama_menu, dp.jumlah, dp.harga_satuan
        FROM detail_paket dp JOIN menu_makanan m ON m.id_menu=dp.id_menu
        ORDER BY dp.id_paket, m.nama_menu""")
    by_package = {}
    for item in components:
        by_package.setdefault(item['id_paket'], []).append(item)
    return render_template("packages.html", packages=rows, components=by_package)

@app.route("/menus")
@login_required
def menus():
    if session.get("user", {}).get("role") == "vendor":
        profile = current_profile("vendor_rekanan", session["user"]["id_user"], "id_vendor")
        rows = query("""SELECT m.*, v.nama_vendor FROM menu_makanan m
            JOIN vendor_rekanan v ON v.id_vendor=m.id_vendor
            WHERE m.id_vendor=%s ORDER BY m.id_menu DESC""", (profile["id_vendor"],)) if profile else []
    else:
        rows = query("""SELECT m.*, v.nama_vendor FROM menu_makanan m
            JOIN vendor_rekanan v ON v.id_vendor=m.id_vendor ORDER BY m.id_menu DESC""")
    return render_template("menus.html", menus=rows)

@app.route("/order/<int:package_id>", methods=["GET", "POST"])
@roles_required("klien")
def order(package_id):
    package = query("""SELECT * FROM paket_catering
        WHERE id_paket=%s AND LOWER(TRIM(nama_paket)) <> 'paket custom'""",
        (package_id,), one=True)
    if not package:
        abort(404)
    client = current_profile("klien", session["user"]["id_user"], "id_klien")
    if not client:
        abort(403)

    if request.method == "POST":
        try:
            guests = int(request.form.get("jumlah_tamu", "0") or 0)
            event_name = request.form.get("nama_acara", "").strip()
            event_date = request.form.get("tanggal_acara", "")
            location = request.form.get("lokasi_acara", "").strip()
            if guests < 1 or guests > int(package["kapasitas"]) or not event_name or not event_date or not location:
                raise ValueError("Periksa data acara dan kapasitas paket.")

            components = query("""SELECT dp.id_menu, dp.jumlah, dp.harga_satuan
                FROM detail_paket dp JOIN menu_makanan m ON m.id_menu=dp.id_menu
                WHERE dp.id_paket=%s AND m.id_vendor=%s""",
                (package_id, package["id_vendor"]))
            selected_items = []
            for item in components:
                qty = max(1, round((int(item["jumlah"]) / max(1, int(package["kapasitas"]))) * guests))
                subtotal = qty * float(item["harga_satuan"])
                selected_items.append((item["id_menu"], qty, subtotal))

            conn = db()
            cur = conn.cursor()
            try:
                cur.execute("""INSERT INTO pesanan_acara
                    (id_klien,id_vendor,id_paket,nama_acara,tanggal_acara,lokasi_acara,jumlah_tamu,total_harga,status_pesanan)
                    VALUES(%s,%s,%s,%s,%s,%s,%s,%s,'menunggu')""",
                    (client["id_klien"], package["id_vendor"], package_id, event_name, event_date,
                     location, guests, float(package["harga"])))
                order_id = cur.lastrowid
                for menu_id, qty, subtotal in selected_items:
                    cur.execute("INSERT INTO detail_menu(id_pesanan,id_menu,jumlah,subtotal) VALUES(%s,%s,%s,%s)",
                                (order_id, menu_id, qty, subtotal))
                conn.commit()
                flash("Pesanan berhasil dibuat dan menunggu konfirmasi vendor.", "success")
                return redirect(url_for("my_orders"))
            except Error:
                conn.rollback()
                raise
            finally:
                cur.close()
                conn.close()
        except (ValueError, TypeError, Error):
            flash("Pesanan gagal disimpan. Periksa data acara, kapasitas paket, dan koneksi database.", "danger")
    return render_template("order.html", package=package)

@app.route("/my-orders")
@roles_required("klien", "vendor", "admin")
def my_orders():
    user = session["user"]
    base_sql = """SELECT o.*,p.nama_paket,v.nama_vendor,k.nama_klien,
        (SELECT status_pembayaran FROM pembayaran pay WHERE pay.id_pesanan=o.id_pesanan ORDER BY pay.id_pembayaran DESC LIMIT 1) AS status_pembayaran
        FROM pesanan_acara o JOIN paket_catering p ON p.id_paket=o.id_paket
        JOIN vendor_rekanan v ON v.id_vendor=o.id_vendor JOIN klien k ON k.id_klien=o.id_klien"""
    if user["role"] == "klien":
        profile = current_profile("klien", user["id_user"], "id_klien")
        rows = query(base_sql + " WHERE o.id_klien=%s ORDER BY o.id_pesanan DESC", (profile["id_klien"],))
    elif user["role"] == "vendor":
        profile = current_profile("vendor_rekanan", user["id_user"], "id_vendor")
        rows = query(base_sql + " WHERE o.id_vendor=%s ORDER BY o.id_pesanan DESC", (profile["id_vendor"],))
    else:
        rows = query(base_sql + " ORDER BY o.id_pesanan DESC")
    return render_template("orders.html", orders=rows)

@app.route("/orders/<int:order_id>")
@roles_required("klien", "vendor", "admin")
def order_detail(order_id):
    user = session["user"]
    order = query("""SELECT o.*,p.nama_paket,v.nama_vendor,k.nama_klien,k.no_telepon AS telepon_klien
        FROM pesanan_acara o JOIN paket_catering p ON p.id_paket=o.id_paket
        JOIN vendor_rekanan v ON v.id_vendor=o.id_vendor JOIN klien k ON k.id_klien=o.id_klien
        WHERE o.id_pesanan=%s""", (order_id,), one=True)
    if not order:
        abort(404)
    if user["role"] == "klien":
        profile = current_profile("klien", user["id_user"], "id_klien")
        if order["id_klien"] != profile["id_klien"]: abort(403)
    elif user["role"] == "vendor":
        profile = current_profile("vendor_rekanan", user["id_user"], "id_vendor")
        if order["id_vendor"] != profile["id_vendor"]: abort(403)
    items = query("SELECT dm.*,m.nama_menu FROM detail_menu dm JOIN menu_makanan m ON m.id_menu=dm.id_menu WHERE dm.id_pesanan=%s", (order_id,))
    payments = query("SELECT * FROM pembayaran WHERE id_pesanan=%s ORDER BY id_pembayaran DESC", (order_id,))
    schedules = query("SELECT * FROM jadwal_pengiriman WHERE id_pesanan=%s ORDER BY tanggal_pengiriman,jam_pengiriman", (order_id,))
    return render_template("order_detail.html", order=order, items=items, payments=payments, schedules=schedules)

@app.route("/orders/<int:order_id>/cancel", methods=["POST"])
@roles_required("klien")
def cancel_order(order_id):
    profile = current_profile("klien", session["user"]["id_user"], "id_klien")
    order = query("SELECT * FROM pesanan_acara WHERE id_pesanan=%s AND id_klien=%s", (order_id, profile["id_klien"]), one=True)
    if not order: abort(404)
    if order["status_pesanan"] != "menunggu":
        flash("Pesanan hanya dapat dibatalkan saat masih menunggu konfirmasi vendor.", "warning")
    else:
        query("UPDATE pesanan_acara SET status_pesanan='dibatalkan' WHERE id_pesanan=%s AND id_klien=%s", (order_id, profile["id_klien"]), commit=True)
        query("UPDATE pembayaran SET status_pembayaran='dibatalkan' WHERE id_pesanan=%s AND status_pembayaran='belum_lunas'", (order_id,), commit=True)
        flash("Pesanan berhasil dibatalkan.", "success")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/vendor/orders/<int:order_id>/status", methods=["POST"])
@roles_required("vendor")
def vendor_order_status(order_id):
    profile = current_profile("vendor_rekanan", session["user"]["id_user"], "id_vendor")
    order = query("SELECT * FROM pesanan_acara WHERE id_pesanan=%s AND id_vendor=%s", (order_id, profile["id_vendor"]), one=True)
    if not order: abort(404)
    action = request.form.get("action", "")
    # Menggunakan enum status yang sudah tersedia di database; tidak perlu migrasi.
    transitions = {
        "accept": ("menunggu", "dikonfirmasi"),
        "reject": ("menunggu", "dibatalkan"),
        "process": ("dikonfirmasi", "diproses"),
        "complete": ("diproses", "selesai"),
    }
    if action not in transitions:
        abort(400)
    expected, target = transitions[action]
    if order["status_pesanan"] != expected:
        flash("Status pesanan sudah berubah atau tindakan tidak sesuai alur.", "warning")
    else:
        query("UPDATE pesanan_acara SET status_pesanan=%s WHERE id_pesanan=%s AND id_vendor=%s",
              (target, order_id, profile["id_vendor"]), commit=True)
        if action == "reject":
            query("UPDATE pembayaran SET status_pembayaran='dibatalkan' WHERE id_pesanan=%s AND status_pembayaran='belum_lunas'", (order_id,), commit=True)
        flash("Pesanan ditolak dan ditandai dibatalkan." if action == "reject" else "Status pesanan berhasil diperbarui.", "success")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/vendor/orders/<int:order_id>/schedule", methods=["POST"])
@roles_required("vendor")
def vendor_schedule(order_id):
    profile = current_profile("vendor_rekanan", session["user"]["id_user"], "id_vendor")
    order = query("SELECT * FROM pesanan_acara WHERE id_pesanan=%s AND id_vendor=%s", (order_id, profile["id_vendor"]), one=True)
    if not order: abort(404)
    if order["status_pesanan"] not in ("dikonfirmasi", "diproses"):
        flash("Jadwal hanya dapat dibuat untuk pesanan yang sudah dikonfirmasi.", "warning")
        return redirect(url_for("order_detail", order_id=order_id))
    tanggal = request.form.get("tanggal_pengiriman", "")
    jam = request.form.get("jam_pengiriman", "")
    alamat = request.form.get("alamat_pengiriman", "").strip()
    if not tanggal or not jam or not alamat:
        flash("Lengkapi tanggal, jam, dan alamat pengiriman.", "danger")
    else:
        query("INSERT INTO jadwal_pengiriman(id_pesanan,tanggal_pengiriman,jam_pengiriman,alamat_pengiriman,status_pengiriman) VALUES(%s,%s,%s,%s,'dijadwalkan')",
              (order_id, tanggal, jam, alamat), commit=True)
        flash("Jadwal pengiriman berhasil ditambahkan.", "success")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/vendor/schedule/<int:schedule_id>/status", methods=["POST"])
@roles_required("vendor")
def vendor_schedule_status(schedule_id):
    profile = current_profile("vendor_rekanan", session["user"]["id_user"], "id_vendor")
    schedule = query("""SELECT j.*,o.id_vendor FROM jadwal_pengiriman j
        JOIN pesanan_acara o ON o.id_pesanan=j.id_pesanan WHERE j.id_jadwal=%s AND o.id_vendor=%s""",
        (schedule_id, profile["id_vendor"]), one=True)
    if not schedule: abort(404)
    status = request.form.get("status")
    if status not in ("dalam_perjalanan", "terkirim", "gagal"):
        abort(400)
    query("UPDATE jadwal_pengiriman SET status_pengiriman=%s WHERE id_jadwal=%s", (status, schedule_id), commit=True)
    flash("Status pengiriman diperbarui.", "success")
    return redirect(url_for("order_detail", order_id=schedule["id_pesanan"]))

@app.route("/vendor/catalog")
@roles_required("vendor")
def vendor_catalog():
    profile = current_profile("vendor_rekanan", session["user"]["id_user"], "id_vendor")
    vid = profile["id_vendor"]
    menus = query("SELECT * FROM menu_makanan WHERE id_vendor=%s ORDER BY id_menu DESC", (vid,))
    packages = query("""SELECT * FROM paket_catering WHERE id_vendor=%s
        AND LOWER(TRIM(nama_paket)) <> 'paket custom' ORDER BY id_paket DESC""", (vid,))
    details = query("""SELECT dp.*, p.nama_paket, m.nama_menu FROM detail_paket dp
        JOIN paket_catering p ON p.id_paket=dp.id_paket
        JOIN menu_makanan m ON m.id_menu=dp.id_menu
        WHERE p.id_vendor=%s AND LOWER(TRIM(p.nama_paket)) <> 'paket custom'
        ORDER BY dp.id_paket, dp.id_detail_paket""", (vid,))
    return render_template("vendor_catalog.html", menus=menus, packages=packages, details=details)

@app.route("/vendor/catalog/<kind>/save", methods=["POST"])
@roles_required("vendor")
def vendor_catalog_save(kind):
    profile = current_profile("vendor_rekanan", session["user"]["id_user"], "id_vendor")
    vid = profile["id_vendor"]
    f = request.form
    try:
        if kind == "menu":
            mid = f.get("id_menu")
            values = (f.get("nama_menu", "").strip(), f.get("deskripsi", "").strip(), f.get("harga", "0"), f.get("kategori", "").strip())
            if not all([values[0], values[1], values[2], values[3]]): raise ValueError()
            if mid:
                query("UPDATE menu_makanan SET nama_menu=%s,deskripsi=%s,harga=%s,kategori=%s WHERE id_menu=%s AND id_vendor=%s", values+(mid,vid), commit=True)
            else:
                query("INSERT INTO menu_makanan(id_vendor,nama_menu,deskripsi,harga,kategori) VALUES(%s,%s,%s,%s,%s)", (vid,)+values, commit=True)
        elif kind == "paket":
            pid = f.get("id_paket")
            values = (f.get("nama_paket", "").strip(), f.get("harga", "0"), f.get("deskripsi", "").strip(), f.get("kapasitas", "0"))
            if not all([values[0], values[1], values[2], values[3]]): raise ValueError()
            if pid:
                query("UPDATE paket_catering SET nama_paket=%s,harga=%s,deskripsi=%s,kapasitas=%s WHERE id_paket=%s AND id_vendor=%s", values+(pid,vid), commit=True)
            else:
                query("INSERT INTO paket_catering(id_vendor,nama_paket,harga,deskripsi,kapasitas) VALUES(%s,%s,%s,%s,%s)", (vid,)+values, commit=True)
        elif kind == "detail":
            did = f.get("id_detail_paket")
            pid, mid, qty, price = f.get("id_paket"), f.get("id_menu"), f.get("jumlah"), f.get("harga_satuan")
            owned = query("SELECT id_paket FROM paket_catering WHERE id_paket=%s AND id_vendor=%s", (pid,vid), one=True)
            menu_owned = query("SELECT id_menu FROM menu_makanan WHERE id_menu=%s AND id_vendor=%s", (mid,vid), one=True)
            if not owned or not menu_owned or int(qty) < 1: raise ValueError()
            if did:
                # Pastikan baris detail yang diedit memang berasal dari paket vendor yang sedang login.
                detail_owned = query("""SELECT dp.id_detail_paket FROM detail_paket dp
                    JOIN paket_catering p ON p.id_paket=dp.id_paket
                    WHERE dp.id_detail_paket=%s AND p.id_vendor=%s""", (did,vid), one=True)
                if not detail_owned: raise ValueError()
                query("""UPDATE detail_paket SET id_paket=%s,id_menu=%s,jumlah=%s,harga_satuan=%s
                    WHERE id_detail_paket=%s AND id_paket IN
                    (SELECT id_paket FROM paket_catering WHERE id_vendor=%s)""",
                    (pid,mid,qty,price,did,vid), commit=True)
            else:
                query("INSERT INTO detail_paket(id_paket,id_menu,jumlah,harga_satuan) VALUES(%s,%s,%s,%s)", (pid,mid,qty,price), commit=True)
        else:
            abort(404)
        flash("Data katalog berhasil disimpan.", "success")
    except (Error, ValueError, TypeError):
        flash("Data gagal disimpan. Periksa isian dan pastikan paket/menu milik akun vendor Anda.", "danger")
    return redirect(url_for("vendor_catalog"))

@app.route("/vendor/catalog/<kind>/<int:record_id>/delete", methods=["POST"])
@roles_required("vendor")
def vendor_catalog_delete(kind, record_id):
    profile = current_profile("vendor_rekanan", session["user"]["id_user"], "id_vendor")
    vid = profile["id_vendor"]
    try:
        if kind == "menu":
            query("DELETE FROM menu_makanan WHERE id_menu=%s AND id_vendor=%s", (record_id,vid), commit=True)
        elif kind == "paket":
            query("DELETE FROM paket_catering WHERE id_paket=%s AND id_vendor=%s", (record_id,vid), commit=True)
        elif kind == "detail":
            query("DELETE dp FROM detail_paket dp JOIN paket_catering p ON p.id_paket=dp.id_paket WHERE dp.id_detail_paket=%s AND p.id_vendor=%s", (record_id,vid), commit=True)
        else: abort(404)
        flash("Data berhasil dihapus jika tidak sedang digunakan transaksi lain.", "success")
    except Error:
        flash("Data tidak dapat dihapus karena masih digunakan pesanan atau detail lain.", "warning")
    return redirect(url_for("vendor_catalog"))

@app.route("/orders/<int:order_id>/payment", methods=["POST"])
@roles_required("klien")
def client_payment(order_id):
    profile = current_profile("klien", session["user"]["id_user"], "id_klien")
    order = query("SELECT * FROM pesanan_acara WHERE id_pesanan=%s AND id_klien=%s", (order_id,profile["id_klien"]), one=True)
    if not order: abort(404)
    if order["status_pesanan"] == "dibatalkan":
        flash("Pesanan yang dibatalkan tidak dapat dibayar.", "warning")
        return redirect(url_for("order_detail", order_id=order_id))
    method = request.form.get("metode_pembayaran", "").strip()
    amount = request.form.get("jumlah_pembayaran", "")
    if method not in ("tunai", "transfer bank", "QRIS", "e-wallet"):
        flash("Pilih metode pembayaran yang tersedia.", "danger")
    else:
        try:
            amount = float(amount)
            if amount <= 0: raise ValueError()
            query("INSERT INTO pembayaran(id_pesanan,metode_pembayaran,jumlah_pembayaran,status_pembayaran,tanggal_pembayaran) VALUES(%s,%s,%s,'belum_lunas',%s)", (order_id,method,amount,date.today()), commit=True)
            flash("Catatan pembayaran berhasil dikirim. Status menunggu verifikasi admin.", "success")
        except (ValueError, Error):
            flash("Jumlah pembayaran tidak valid atau gagal disimpan.", "danger")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/admin/crud")
@roles_required("admin")
def crud_home():
    stats = {t: query(f"SELECT COUNT(*) AS n FROM `{t}`", one=True)["n"] for t in TABLES}
    return render_template("crud_home.html", stats=stats)

@app.route("/admin/crud/<table>")
@roles_required("admin")
def crud_list(table):
    if table not in TABLES:
        abort(404)
    cols = schema_columns(table)
    pk = primary_key(table)
    rows = query(f"SELECT * FROM `{table}` ORDER BY `{pk}` DESC")
    return render_template("crud_list.html", table=table, columns=cols, rows=rows, pk=pk)

@app.route("/admin/crud/<table>/new", methods=["GET", "POST"])
@app.route("/admin/crud/<table>/<int:record_id>/edit", methods=["GET", "POST"])
@roles_required("admin")
def crud_form(table, record_id=None):
    if table not in TABLES:
        abort(404)
    cols = schema_columns(table)
    pk = primary_key(table)
    existing = None
    if record_id is not None:
        existing = query(f"SELECT * FROM `{table}` WHERE `{pk}`=%s", (record_id,), one=True)
        if not existing:
            abort(404)
    if request.method == "POST":
        data = {}
        for col in cols:
            name = col["name"]
            if name == pk and "auto_increment" in col["extra"]:
                continue
            if name not in request.form:
                continue
            value = request.form.get(name)
            if table == "akun_pengguna" and name == "password":
                if record_id is not None and not value:
                    continue
                value = generate_password_hash(value)
            data[name] = value if value != "" else None
        try:
            if record_id is None:
                names = list(data.keys())
                sql = f"INSERT INTO `{table}` ({','.join(f'`{n}`' for n in names)}) VALUES ({','.join(['%s']*len(names))})"
                query(sql, tuple(data.values()), commit=True)
                flash("Data berhasil ditambahkan.", "success")
            else:
                sets = ",".join(f"`{n}`=%s" for n in data)
                query(f"UPDATE `{table}` SET {sets} WHERE `{pk}`=%s",
                      tuple(data.values()) + (record_id,), commit=True)
                flash("Data berhasil diperbarui.", "success")
            return redirect(url_for("crud_list", table=table))
        except Error as exc:
            flash("Gagal menyimpan data. Periksa kolom wajib, foreign key, dan data unik. Detail: " + str(exc), "danger")
    fields = []
    for col in cols:
        if col["name"] == pk and "auto_increment" in col["extra"]:
            continue
        fields.append({"column": col, "options": field_options(table, col),
                       "value": (existing or {}).get(col["name"], "")})
    return render_template("crud_form.html", table=table, fields=fields,
                           editing=existing is not None, pk=pk, record_id=record_id)

@app.route("/admin/crud/<table>/<int:record_id>/delete", methods=["POST"])
@roles_required("admin")
def crud_delete(table, record_id):
    if table not in TABLES:
        abort(404)
    pk = primary_key(table)
    try:
        query(f"DELETE FROM `{table}` WHERE `{pk}`=%s", (record_id,), commit=True)
        flash("Data berhasil dihapus.", "success")
    except Error:
        flash("Data tidak dapat dihapus karena masih dipakai tabel lain. Hapus data turunannya terlebih dahulu.", "danger")
    return redirect(url_for("crud_list", table=table))

@app.errorhandler(403)
def forbidden(_):
    return render_template("message.html", title="Akses ditolak", message="Akun Anda tidak memiliki izin untuk membuka halaman ini."), 403

@app.errorhandler(404)
def not_found(_):
    return render_template("message.html", title="Halaman tidak ditemukan", message="Halaman atau data yang dicari tidak tersedia."), 404

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
