# Agenda Maba

Agenda Maba membantu mahasiswa baru melihat jadwal kuliah mingguan dan tenggat tugas dalam satu jendela. Aplikasi menolak jadwal yang bentrok, mengurutkan tugas berdasarkan tenggat, dan menyimpan perubahan secara otomatis di komputer pengguna.

Proyek ini dikembangkan oleh kelompok **Bantai Semester Depan** untuk mata kuliah Pemrograman Berorientasi Objek (PBO), kelas E, Program Studi Teknologi Informasi, Universitas Muhammadiyah Yogyakarta.

![Contoh tampilan Agenda Maba dengan empat kelas pada hari Rabu dan tiga tugas aktif](docs/agenda-maba.png)

## Cara menjalankan

Gunakan Python 3 dengan Tkinter untuk tampilan desktop. Aplikasi hanya menggunakan pustaka standar Python dan telah diuji di Windows dengan Python 3.14.7.

Jika belum memiliki salinan proyek, jalankan perintah berikut di terminal dengan Git terpasang.

```bash
git clone https://github.com/xyerakovalskia/PEBEO.git
cd PEBEO
```

Jika folder proyek sudah terbuka di VS Code, pilih **Terminal → New Terminal** dan langsung jalankan salah satu versi di bawah ini. Pastikan kedua berkas Python berada dalam folder yang sama.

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

Kedua versi menggunakan jam lokal 24 jam dengan dua digit untuk jam dan menit. Ketik `08:05` untuk pukul delapan lewat lima menit. Aplikasi menolak `8:5`, `08.05`, dan `24:00`. Rentang yang diterima adalah `00:00` hingga `23:59`.

## Contoh uji bentrok jadwal

Masukkan jadwal berikut secara berurutan pada hari Rabu. Jika aplikasi menolak jadwal kedua, ubah jam mulainya di formulir yang sama.

| Mata kuliah | Ruang | Jam | Hasil yang diharapkan |
| --- | --- | --- | --- |
| PBO | A-201 | 08:00–09:40 | Jadwal tersimpan. |
| Kalkulus | B-101 | 09:00–10:30 | Aplikasi menolak jadwal karena kedua kelas bertumpang tindih selama 40 menit. |
| Kalkulus | B-101 | 09:40–10:30 | Jadwal tersimpan karena Kalkulus dimulai tepat saat PBO berakhir. |

Untuk memeriksa penyimpanan, tutup aplikasi desktop, jalankan versi terminal, lalu pilih menu `2`. Kedua kelas yang berhasil disimpan akan muncul kembali.

## Penyimpanan dan pencadangan

Kedua versi menggunakan berkas **`data_agenda/agenda.json`** di dalam folder proyek. Aplikasi membuat berkas ini saat pertama kali menyimpan jadwal atau tugas. Setiap salinan proyek memiliki agenda lokal sendiri.

- **Mencadangkan data** — Salin `agenda.json` ke lokasi lain. Git mengabaikan folder `data_agenda/`, jadi mengunduh ulang repositori tidak akan memulihkan agenda pribadi.
- **Memulihkan data** — Tutup kedua versi aplikasi. Simpan salinan data saat ini jika masih diperlukan, lalu letakkan berkas cadangan di `data_agenda/agenda.json` dan buka kembali aplikasi.
- **Jika muncul pesan “Data berubah di luar aplikasi”** — Buka ulang agenda agar aplikasi membaca data terbaru, lalu ulangi perubahan yang belum tersimpan. Ini mencegah satu jendela menimpa perubahan dari jendela lain.
- **Jika berkas berisi zona waktu** — Aplikasi menolak membuka jadwal dengan penanda seperti `Z` atau `+07:00` dan membiarkan berkas asli tetap utuh. Buat salinan cadangan sebelum memperbaiki jam. Pastikan nilai `mulai` dan `akhir` sesuai waktu lokal kampus, misalnya `08:05:00`. Aplikasi menulis detik secara otomatis saat menyimpan data.

## Struktur proyek

| Berkas | Isi |
| --- | --- |
| [`agenda_maba.py`](agenda_maba.py) | Kelas inti, validasi jadwal, penyimpanan JSON, dan menu terminal. |
| [`agenda_ui.py`](agenda_ui.py) | Antarmuka Tkinter dengan jendela utama, panel daftar, formulir, dan kalender. |
| [`test_agenda.py`](test_agenda.py) | Uji otomatis untuk format jam dan pembacaan berkas jadwal. |
| [`diagram_agenda.puml`](diagram_agenda.puml) | Diagram kelas dan diagram *use case* dalam format PlantUML. |
| [`.gitignore`](.gitignore) | Aturan Git untuk mengabaikan data agenda pribadi dan berkas sementara Python. |

## Pengujian otomatis

Jalankan `python -m unittest -v test_agenda` dari folder proyek. Pengujian memakai folder sementara sehingga data agenda pribadi tetap aman.

## Penerapan konsep PBO

Kelas `Agenda` mengelola daftar objek `JadwalKuliah` dan `Tugas`. Kedua antarmuka menggunakan kelas ini sehingga aturan bentrok dan penyimpanannya sama.

| Konsep | Contoh dalam program |
| --- | --- |
| Abstraksi | Kelas abstrak `Kegiatan` mewajibkan kelas turunannya menyediakan metode `ringkasan()`. |
| Pewarisan | `JadwalKuliah` dan `Tugas` mewarisi validasi nama mata kuliah dari `Kegiatan`. |
| Polimorfisme | Fungsi `tampilkan()` memanggil `item.ringkasan()`. Objek jadwal menampilkan jam dan ruang, sedangkan objek tugas menampilkan tenggat dan status. |
| Enkapsulasi | `Tugas` menyimpan status penyelesaian dalam atribut privat `__selesai`. Metode `tandai_selesai()` mencegah tugas yang sama ditandai selesai dua kali. |
