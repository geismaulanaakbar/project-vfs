"# project-vfs" 
# Virtual File Explorer

**Virtual File Explorer** adalah aplikasi pengelola file dan folder sederhana yang dikembangkan menggunakan bahasa pemrograman Python dengan library Tkinter sebagai antarmuka grafis (GUI).

Aplikasi ini dibuat untuk mensimulasikan cara kerja file explorer pada sistem operasi desktop. Pengguna dapat mengelola file dan folder melalui satu aplikasi dengan tampilan yang sederhana dan mudah digunakan.

Aplikasi ini menggunakan konsep Virtual File System (VFS), yaitu sistem pengelolaan file secara virtual yang memiliki direktori penyimpanan tersendiri di dalam folder `storage`.

## Tujuan Aplikasi

Tujuan dari pembuatan aplikasi Virtual File Explorer adalah:

- Memahami konsep pengelolaan file dan folder.
- Menerapkan pemisahan antara frontend dan backend.
- Mempelajari penggunaan Python dalam pembuatan aplikasi GUI.
- Memahami konsep direktori dan struktur penyimpanan file.
- Mengimplementasikan operasi dasar pengelolaan file.

## Fitur Aplikasi

Berikut adalah fitur yang tersedia pada Virtual File Explorer:

| Fitur | Deskripsi |
|---|---|
| Import File | Mengimpor satu atau beberapa file dari komputer ke dalam penyimpanan aplikasi. |
| Create Folder | Membuat folder baru. |
| Create File | Membuat file kosong baru. |
| Open Folder | Membuka folder dengan klik dua kali. |
| Open File | Membuka file menggunakan aplikasi bawaan sistem operasi. |
| Back Navigation | Kembali ke direktori sebelumnya. |
| Rename | Mengubah nama file atau folder. |
| Delete | Menghapus file atau folder. |
| Copy | Menyalin file atau folder. |
| Cut & Paste | Memindahkan file atau folder. |
| Search | Mencari file dan folder berdasarkan nama. |
| Sorting | Mengurutkan daftar file dan folder. |
| Properties | Melihat informasi atau properti file dan folder. |
| Text Preview | Melihat pratinjau isi file berbasis teks. |
| Select All | Memilih seluruh item yang tersedia. |

## Teknologi yang Digunakan

- **Python** – Bahasa pemrograman utama.
- **Tkinter** – Library untuk membangun tampilan antarmuka (GUI).
- **OS Module** – Mengelola direktori dan berinteraksi dengan sistem operasi.
- **Shutil Module** – Membantu proses penyalinan dan pemindahan file.
- **File System** – Digunakan sebagai dasar pengelolaan file dan folder.

## Struktur Folder

Project ini menggunakan pemisahan kode menjadi tiga bagian utama, yaitu main, frontend, dan backend.

```text
Virtual-File-Explorer/
│
├── main.py
├── frontend.py
├── backend.py
├── storage/
│   └── (Tempat penyimpanan file dan folder)
│
└── README.md
```

### Penjelasan Struktur

**1. main.py**

Berfungsi sebagai file utama untuk menjalankan aplikasi. File ini menginisialisasi jendela aplikasi dan menghubungkan bagian frontend dengan backend.

**2. frontend.py**

Berfungsi sebagai bagian antarmuka pengguna (GUI). Seluruh tampilan dan interaksi pengguna dikelola di sini, seperti tombol, daftar file, navigasi folder, dan pencarian.

**3. backend.py**

Berfungsi sebagai bagian pengolahan data dan sistem file. Bagian ini menangani proses pembuatan, penghapusan, pengubahan nama, pencarian, penyalinan, pemindahan, dan pengelolaan file maupun folder.

**4. storage/**

Merupakan direktori utama penyimpanan virtual. Semua file dan folder yang dikelola melalui aplikasi disimpan di dalam direktori ini.

## Alur Kerja Aplikasi (Application Flow)

Secara umum, aplikasi bekerja dengan menghubungkan tiga komponen utama, yaitu `main.py`, `frontend.py`, dan `backend.py`.

### Flow Aplikasi

```text
          START
            |
            v
       main.py
            |
            v
    Inisialisasi Aplikasi
            |
            v
       frontend.py
            |
            v
    Menampilkan GUI
            |
            v
     Interaksi Pengguna
            |
            v
       backend.py
            |
            v
     Memproses Perintah
            |
            v
       storage/
            |
            v
    Memperbarui Data File
            |
            v
     Refresh Tampilan GUI
            |
            v
       Aplikasi Berjalan
```

### Penjelasan Alur Kerja

1. **Aplikasi Dimulai**  
   Pengguna menjalankan file `main.py` untuk memulai aplikasi.

2. **Inisialisasi Sistem**  
   Program mempersiapkan jendela aplikasi serta menghubungkan frontend dan backend.

3. **Menampilkan Antarmuka**  
   Frontend menampilkan daftar file dan folder yang tersedia di dalam direktori `storage`.

4. **Interaksi Pengguna**  
   Pengguna dapat melakukan berbagai operasi seperti import file, membuat folder, menghapus, mengganti nama, menyalin, memindahkan, dan mencari file.

5. **Pemrosesan Backend**  
   Setiap perintah dari frontend diteruskan ke backend untuk diproses.

6. **Pengelolaan Storage**  
   Backend melakukan operasi terhadap file dan folder yang berada di dalam direktori `storage`.

7. **Memperbarui Tampilan**  
   Setelah operasi selesai, frontend memperbarui daftar file dan folder agar sesuai dengan kondisi penyimpanan terbaru.

8. **Aplikasi Siap Digunakan Kembali**  
   Pengguna dapat melanjutkan operasi lainnya sampai aplikasi ditutup.

## Cara Kerja Sistem Penyimpanan

Aplikasi menggunakan folder `storage` sebagai direktori utama untuk menyimpan seluruh data yang dikelola.

Ketika pengguna melakukan import file, aplikasi akan menyalin file dari lokasi asal ke dalam direktori `storage`. File asli pada komputer tidak dipindahkan atau dihapus.

Seluruh operasi pengelolaan file melalui aplikasi dibatasi pada direktori penyimpanan tersebut.

## Cara Menjalankan Aplikasi

Pastikan Python sudah terinstal pada komputer.

**1. Clone Repository**

```bash
git clone https://github.com/USERNAME/Virtual-File-Explorer.git
```

**2. Masuk ke Folder Project**

```bash
cd Virtual-File-Explorer
```

**3. Jalankan Aplikasi**

```bash
python main.py
```

Aplikasi akan menampilkan jendela Virtual File Explorer dan siap digunakan.

## Penanganan Kesalahan

Aplikasi juga memiliki penanganan kesalahan untuk beberapa kondisi, seperti:

- Nama file atau folder yang sudah digunakan.
- File atau folder yang tidak ditemukan.
- Operasi terhadap lokasi yang tidak valid.
- Kesalahan ketika melakukan pengelolaan file.

Hal ini bertujuan agar aplikasi dapat berjalan lebih terstruktur dan mengurangi kesalahan ketika pengguna melakukan operasi.

## Pengembangan Selanjutnya

Aplikasi ini masih dapat dikembangkan dengan beberapa penambahan fitur, seperti:

- Tampilan antarmuka yang lebih modern.
- Dukungan preview berbagai format file.
- Pengelolaan file dengan lebih banyak pilihan.
- Penambahan sistem keamanan dan validasi.
- Pengembangan fitur manajemen direktori.

## Kesimpulan

Virtual File Explorer merupakan aplikasi sederhana untuk mengelola file dan folder menggunakan Python. Dengan menerapkan pemisahan frontend dan backend, aplikasi ini memiliki struktur program yang lebih terorganisir dan mudah dikembangkan.

Melalui project ini, diharapkan dapat memahami bagaimana proses pengelolaan file bekerja, mulai dari interaksi pengguna, pemrosesan perintah, hingga penyimpanan data dalam suatu sistem file virtual.

---

**Project:** Virtual File Explorer  
**Language:** Python  
**Interface:** Tkinter  
**Architecture:** Frontend & Backend Separation