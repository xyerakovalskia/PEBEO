# Agenda Maba

Agenda Maba membantu mahasiswa baru melihat jadwal kuliah mingguan dan tenggat tugas dalam satu jendela. Aplikasi menolak jadwal yang bentrok, mengurutkan tugas berdasarkan tenggat, dan menyimpan perubahan secara otomatis di komputer pengguna.

Proyek ini dikembangkan oleh kelompok **Bantai Semester Depan** untuk mata kuliah Pemrograman Berorientasi Objek (PBO), kelas E, Program Studi Teknologi Informasi, Universitas Muhammadiyah Yogyakarta.

![Contoh tampilan Agenda Maba dengan empat kelas pada hari Rabu dan tiga tugas aktif](docs/agenda-maba.png)

## Cara menjalankan

Pilih versi web, desktop, atau terminal. Proyek ini telah diuji di Windows dengan Python 3.14.7. Desktop memakai Tkinter, sedangkan versi web memakai Flask dan SQLite.

Jika belum memiliki salinan proyek, jalankan perintah berikut di terminal dengan Git terpasang.

```bash
git clone https://github.com/xyerakovalskia/PEBEO.git
cd PEBEO
```

Jika folder proyek sudah terbuka di VS Code, pilih **Terminal → New Terminal**. Jalankan perintah dari folder utama yang memuat `agenda_maba.py` dan subfolder `web/`.

### Versi web lokal

![Halaman masuk Agenda Maba dengan pilihan untuk membuat akun](web/pratinjau.png)

Pasang Flask sekali, lalu jalankan server lokal.

```bash
python -m pip install -r web/requirements.txt
python web/app.py
```

Buka [Agenda Maba di browser](http://127.0.0.1:5050). Jika belum masuk, isi username dan password lalu pilih **Masuk**. Pengguna baru bisa memilih **Buat akun** di bawah formulir. Isi nama panggilan, username, password minimal 8 karakter dan konfirmasi password. Setelah pendaftaran berhasil, aplikasi membuka agenda pribadi yang masih kosong.

- **Beranda** menampilkan jadwal per hari, tugas aktif terdekat, dan progres penyelesaian tugas.
- **Jadwal** menampilkan kelas setiap minggu dan menolak jam bentrok. Pilih menu tiga titik untuk mengedit atau menghapus kelas.
- **Tugas** menyediakan pencarian, filter status, dan kotak centang untuk menyelesaikan atau membuka kembali tugas.
- **Kalender** menampilkan kelas dan tenggat pada tanggal yang dipilih. Ikon bulan atau matahari mengganti tema tampilan.

Setiap akun mempunyai jadwal dan tugas sendiri. Selama sesi aktif, membuka ulang web akan menampilkan agenda. Untuk kembali ke halaman login, klik foto profil di kanan atas lalu pilih **Keluar**. Jadwal dan tugas tetap tersimpan.

Server lokal hanya menerima koneksi dari komputer yang menjalankannya. Tekan **Ctrl+C** di terminal untuk menghentikannya. Untuk membuka kembali web, jalankan `python web/app.py`. Agar teman bisa mengaksesnya lewat internet, ikuti [panduan Railway](#hosting-di-railway).

### Hosting di Railway

1. Di [Railway](https://railway.com/), buat proyek dengan **Deploy from GitHub Repo**. Pilih `xyerakovalskia/PEBEO`, cabang `main`. Biarkan **Root Directory** di akar repositori karena web memerlukan `agenda_maba.py`.
2. Pasang **Volume** pada layanan web dengan **Mount Path** `/data`. Pakai satu replika. Railway mengisi `RAILWAY_VOLUME_MOUNT_PATH` otomatis. Jangan mengisinya secara manual. Jika deploy pertama sudah berjalan tanpa volume, pasang volume lalu deploy ulang.
3. Di **Settings**, isi **Healthcheck Path** dengan `/healthz`. Biarkan **Start Command** kosong agar Railway memakai [Dockerfile](Dockerfile). Waitress mendengarkan port yang diberikan Railway melalui `PORT`.
4. Terapkan perubahan dan tunggu sampai layanan aktif. Di **Settings → Networking**, klik **Generate Domain**. Buka alamat HTTPS yang dihasilkan. Alamat `/healthz` harus menampilkan `{"status":"ok"}`.
5. Sebelum membagikan tautan, aktifkan jadwal **Daily** di tab **Backups** dan pastikan cadangan pertama berhasil. Buat akun uji, simpan satu jadwal dan satu tugas, lalu deploy ulang dengan volume yang sama. Masuk dari perangkat lain dan periksa kedua data itu.

**Data online terpisah dari laptop.** Volume baru dimulai dengan agenda kosong. Siapa pun yang mendapat tautan dapat mendaftar. Untuk membuka agenda yang sama di HP dan laptop, gunakan alamat Railway dan akun yang sama pada kedua perangkat.

**Jika deploy gagal dengan pesan “Pasang Railway Volume”**, periksa apakah volume sudah terhubung ke layanan web pada environment yang benar. Jika sebelumnya sudah ada data, hubungkan kembali volume lama. Membuat volume baru akan membuka database kosong.

Panduan resmi tersedia untuk [Dockerfile](https://docs.railway.com/builds/dockerfiles), [volume](https://docs.railway.com/volumes), [healthcheck](https://docs.railway.com/deployments/healthchecks), dan [domain publik](https://docs.railway.com/networking/public-networking).

### Versi desktop

```bash
python agenda_ui.py
```

- **Jadwal kuliah** — Klik **+ Jadwal**, isi mata kuliah, hari, jam mulai, jam selesai, dan ruang. Gunakan format 24 jam (`HH:MM`), lalu klik **Simpan jadwal**. Pilih hari untuk menyaring daftar kelas.
- **Daftar tugas** — Klik **+ Tugas**, isi mata kuliah dan judul, pilih tenggat di kalender, lalu klik **Simpan tugas**. Tugas dengan tenggat paling awal muncul di atas.
- **Status tugas** — Centang kotak di samping judul dan konfirmasi untuk menandai tugas selesai. Filter **Aktif** mencakup tugas yang terlambat. Pilih **Semua** untuk melihat seluruh tugas.

### Versi terminal

```bash
python agenda_maba.py
```

| Menu | Tindakan |
| --- | --- |
| `1` dan `2` | Tambah atau lihat jadwal kuliah. |
| `3` dan `4` | Tambah atau lihat tugas. Masukkan tenggat dalam format `YYYY-MM-DD`, misalnya `2026-12-17`. |
| `5` | Tandai tugas selesai. Periksa nomor tugas sebelum menekan Enter karena perubahan langsung tersimpan tanpa konfirmasi tambahan. |
| `0` | Keluar dari aplikasi. |

Ketiga versi menggunakan jam lokal 24 jam dengan dua digit untuk jam dan menit. Ketik `08:05` untuk pukul delapan lewat lima menit. Aplikasi menolak `8:5`, `08.05`, dan `24:00`. Rentang yang diterima adalah `00:00` hingga `23:59`. Kolom jam di web mengikuti tampilan waktu browser.

## Contoh uji bentrok jadwal

Masukkan jadwal berikut secara berurutan pada hari Rabu. Jika aplikasi menolak jadwal kedua, ubah jam mulainya di formulir yang sama.

| Mata kuliah | Ruang | Jam | Hasil yang diharapkan |
| --- | --- | --- | --- |
| PBO | A-201 | 08:00–09:40 | Jadwal tersimpan. |
| Kalkulus | B-101 | 09:00–10:30 | Aplikasi menolak jadwal karena kedua kelas bertumpang tindih selama 40 menit. |
| Kalkulus | B-101 | 09:40–10:30 | Jadwal tersimpan karena Kalkulus dimulai tepat saat PBO berakhir. |

Untuk memeriksa penyimpanan, tutup aplikasi desktop, jalankan versi terminal, lalu pilih menu `2`. Kedua kelas yang berhasil disimpan akan muncul kembali.

## Penyimpanan dan pencadangan

### Web di Railway

Dengan mount path `/data`, akun, jadwal, dan tugas tersimpan di `/data/agenda.sqlite3`. Kunci sesi ada di `/data/secret.key`. Pertahankan volume yang sama setiap kali memperbarui kode. GitHub menyimpan kode aplikasi, sehingga mengunduh ulang proyek tidak memulihkan data akun.

- Buat cadangan manual sebelum mengubah struktur database. Periksa jadwal, batas penyimpanan, dan biaya di Railway.
- Untuk memeriksa cadangan, buka **Backups**, pilih cadangan berdasarkan waktu, lalu pilih **Restore into new service** bila tersedia. Periksa datanya dahulu. Pemulihan langsung ke layanan utama bisa mengembalikan agenda ke kondisi sebelum perubahan terbaru.
- Jangan hapus volume lama sebelum salinan terverifikasi. Jangan unggah database atau kunci sesi ke GitHub. Lihat [panduan pencadangan dan pemulihan Railway](https://docs.railway.com/volumes/backups).

### Web lokal

Flask menyimpan akun dan agenda di **`web/instance/agenda.sqlite3`**. Server menyimpan hash password dan menggunakan `web/instance/secret.key` untuk menandatangani sesi. Git mengabaikan seluruh folder ini. Untuk membuat cadangan, hentikan server dan salin database ke tempat pribadi yang aman. Jangan bagikan database atau kunci sesi. Web tidak menyinkronkan data dengan desktop, terminal, atau salinan lain dari GitHub.

### Desktop dan terminal

Kedua versi ini menggunakan berkas **`data_agenda/agenda.json`** di dalam folder proyek. Aplikasi membuat berkas ini saat pertama kali menyimpan jadwal atau tugas. Setiap salinan proyek memiliki agenda lokal sendiri.

- **Mencadangkan data** — Salin `agenda.json` ke lokasi lain. Git mengabaikan folder `data_agenda/`, jadi mengunduh ulang repositori tidak akan memulihkan agenda pribadi.
- **Memulihkan data** — Tutup kedua versi aplikasi. Simpan salinan data saat ini jika masih diperlukan, lalu letakkan berkas cadangan di `data_agenda/agenda.json` dan buka kembali aplikasi.
- **Jika muncul pesan “Data berubah di luar aplikasi”** — Buka ulang agenda agar aplikasi membaca data terbaru, lalu ulangi perubahan yang belum tersimpan. Ini mencegah satu jendela menimpa perubahan dari jendela lain.
- **Jika berkas berisi zona waktu** — Aplikasi menolak membuka jadwal dengan penanda seperti `Z` atau `+07:00` dan membiarkan berkas asli tetap utuh. Buat salinan cadangan sebelum memperbaiki jam. Pastikan nilai `mulai` dan `akhir` sesuai waktu lokal kampus, misalnya `08:05:00`. Aplikasi menulis detik secara otomatis saat menyimpan data.

## Struktur proyek

| Berkas | Isi |
| --- | --- |
| [`agenda_maba.py`](agenda_maba.py) | Kelas inti, validasi jadwal, penyimpanan JSON, dan menu terminal. |
| [`agenda_ui.py`](agenda_ui.py) | Antarmuka Tkinter dengan jendela utama, panel daftar, formulir, dan kalender. |
| [`web/app.py`](web/app.py) | Server Flask, pendaftaran, login, sesi, dan API agenda. |
| [`web/model.py`](web/model.py) | Penyimpanan SQLite per akun dengan validasi jadwal dan tugas dari `agenda_maba.py`. |
| [`web/templates/`](web/templates/) dan [`web/static/`](web/static/) | HTML, CSS, JavaScript, ilustrasi, [ikon Lucide](web/static/lucide-license.txt), dan [font Plus Jakarta Sans](web/static/font-license.txt). |
| [`web/test_web.py`](web/test_web.py) | Tes akun, pemisahan data, jadwal, dan tugas. |
| [`Dockerfile`](Dockerfile) dan [`.dockerignore`](.dockerignore) | Server produksi Waitress dan pemilihan berkas yang masuk ke image. |
| [`web/cek_railway.py`](web/cek_railway.py) | Simulasi volume dan mulai ulang untuk menguji konfigurasi hosting. |
| [`test_agenda.py`](test_agenda.py) | Uji otomatis untuk format jam dan pembacaan berkas jadwal. |
| [`diagram_agenda.puml`](diagram_agenda.puml) | Diagram kelas dan diagram *use case* dalam format PlantUML. |
| [`.gitignore`](.gitignore) | Aturan Git untuk mengabaikan data agenda pribadi dan berkas sementara Python. |

## Pengujian otomatis

Jalankan `python -m unittest -v test_agenda` untuk lima tes program awal. Setelah memasang Flask, jalankan `python -m unittest discover -v` untuk menjalankan 12 tes aplikasi, termasuk tujuh tes web. Pengujian memakai folder sementara sehingga data agenda pribadi tetap aman.

Jalankan `python -m web.cek_railway` secara terpisah untuk tiga tes hosting. Tes memeriksa penolakan startup tanpa volume, penyimpanan akun dan agenda setelah mulai ulang, serta respons `/healthz` saat database hilang. Tes ini menggunakan folder sementara dan tidak membutuhkan akun Railway.

## Penerapan konsep PBO

Kelas `Agenda` mengelola objek `JadwalKuliah` dan `Tugas` untuk desktop dan terminal. Kelas `AgendaWeb` menggunakan dua kelas kegiatan yang sama, termasuk metode `bentrok()`, lalu menyimpan perubahan sesuai pemilik akun di SQLite.

| Konsep | Contoh dalam program |
| --- | --- |
| Abstraksi | Kelas abstrak `Kegiatan` mewajibkan kelas turunannya menyediakan metode `ringkasan()`. |
| Pewarisan | `JadwalKuliah` dan `Tugas` mewarisi validasi nama mata kuliah dari `Kegiatan`. |
| Polimorfisme | Fungsi `tampilkan()` memanggil `item.ringkasan()`. Objek jadwal menampilkan jam dan ruang, sedangkan objek tugas menampilkan tenggat dan status. |
| Enkapsulasi | `Tugas` menyimpan status penyelesaian dalam atribut privat `__selesai`. Metode `tandai_selesai()` mencegah tugas yang sama ditandai selesai dua kali. |
