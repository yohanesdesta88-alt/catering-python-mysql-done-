DAPURKITA - SISTEM MANAJEMEN CATERING & ACARA PERNIKAHAN

Teknologi:
- Python Flask untuk backend
- HTML dan CSS sederhana untuk tampilan
- MySQL untuk penyimpanan data
- Tidak menggunakan JavaScript

Alur penggunaan:
1. Buka alamat website. Pengguna yang belum login akan diarahkan ke halaman Masuk.
2. Pengguna baru dapat memilih Daftar akun sebagai Klien atau Vendor.
3. Setelah berhasil login, pengguna masuk ke halaman Beranda dan Dashboard sesuai perannya.
4. Vendor mengelola menu, paket catering, dan komposisi paket miliknya sendiri.
5. Klien melihat paket yang tersedia dari berbagai vendor dan memesan paket yang disediakan vendor.
6. Admin dapat melihat ringkasan dan mengelola 10 tabel melalui menu Database.

Catatan:
- Struktur database db_catering_dan_acara_pernikahan.sql tidak diubah.
- Fitur Paket Custom tidak digunakan pada versi ini.
- Baris Paket Custom lama (jika sudah ada dari percobaan sebelumnya) tidak dihapus dari database, tetapi disembunyikan dari katalog.
- Dashboard dipertahankan.
- Setiap vendor hanya dapat mengelola katalog miliknya sendiri.

Persiapan:
1. Jalankan MySQL melalui Laragon.
2. Buat/import database db_catering_dan_acara_pernikahan jika belum tersedia.
3. Salin .env.example menjadi .env dan sesuaikan koneksi database.
4. Instal dependensi: pip install -r requirements.txt
5. Jalankan run_windows.bat atau python app.py.

Akun:
- Daftar akun melalui halaman Daftar akun.
- Admin mengikuti akun admin yang sudah tersedia di database.
