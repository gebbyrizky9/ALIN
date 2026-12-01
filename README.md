# Vector Valley - Starter Kit Aljabar Linear (Bab 3)

Proyek pembelajaran berbasis proyek (*Project-Based Learning*) menggunakan game RPG bergaya Game Boy Advance ($240 \times 160$ piksel) yang berjalan di peramban dengan **Rust + WebAssembly (WASM)** dan menggunakan **Axum + SQLite** di sisi server.

Mahasiswa bertugas mengimplementasikan fondasi matematika **Bab 3: Ruang Vektor Euclidean** (*Elementary Linear Algebra* - Howard Anton), memodifikasi mekanik game berbasis vektor, serta memperbarui skema basis data SQLite untuk menyimpan progres permainan.

| Atribut | Keterangan |
| :--- | :--- |
| **Mata Kuliah** | Aljabar Linear (Praktikum) / *Linear Algebra (Practicum)* |
| **Kode / SKS / Sifat** | `25TI2103` • 1 SKS • Wajib • Semester III (Kelompok: Multimedia) |
| **Bentuk & Metode** | Tutorial, Praktik • *Problem-Based Learning, Project-Based Learning* |
| **Media** | Luring atau daring (pengembangan lokal dengan Cargo dan `rust-analyzer`) |
| **Program Studi / Jurusan** | Sarjana Terapan (D4) Teknik Informatika - Teknik Komputer & Informatika |
| **Penyusun** | Muhammad Rizqi Sholahuddin |
| **Repositori Starter (GitHub)** | **[`kyeiki/25ti2103-alin`](https://github.com/kyeiki/25ti2103-alin.git)** (branch `main`) |
| **Pengumpulan & Penilaian** | **Microsoft Teams (Assignments - LMS Kampus)** |

---

## 1. Prasyarat dan Perangkat Lunak yang Diperlukan

Pasang perangkat lunak berikut sebelum mulai. Petunjuk untuk Windows, macOS, dan Linux tersedia di [panduan instalasi](docs/PANDUAN_INSTALASI.md).

### Perangkat Lunak Wajib
1. **C/C++ Build Tools** *(untuk menautkan program Rust dan mengompilasi SQLite dengan fitur `bundled`)*:
   - **Windows:** [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) (centang beban kerja **"Desktop development with C++"**).
   - **macOS:** Xcode Command Line Tools (`xcode-select --install`).
   - **Linux (Ubuntu/Debian):** `sudo apt update && sudo apt install -y build-essential pkg-config curl`.
2. **Rust & Cargo:** Unduh melalui [rustup.rs](https://rustup.rs/) (`rustup-init.exe` di Windows, atau skrip `curl` di macOS/Linux).
3. **Target WebAssembly (`wasm32-unknown-unknown`):**
   ```bash
   rustup target add wasm32-unknown-unknown
   ```
4. **`wasm-pack`:** Unduh installer (`wasm-pack-init.exe` untuk Windows atau skrip `init.sh` untuk macOS dan Linux) dari [wasm-bindgen.github.io/wasm-pack/installer/](https://wasm-bindgen.github.io/wasm-pack/installer/), atau pasang melalui Cargo dengan perintah berikut.
   ```bash
   cargo install wasm-pack
   ```
5. **Git:** Unduh di [git-scm.com/downloads](https://git-scm.com/downloads) untuk `git clone https://github.com/kyeiki/25ti2103-alin.git` (pengumpulan tugas & penilaian dilakukan melalui **Microsoft Teams**, bukan GitHub Classroom).
6. **Peramban modern** (Chrome, Edge, Firefox, atau Safari) dan **koneksi internet saat kompilasi pertama** agar crate Rust dan `wasm-opt` dapat diunduh secara otomatis.

### Disarankan / Opsional
- **Visual Studio Code** ([code.visualstudio.com](https://code.visualstudio.com/)) + ekstensi **`rust-analyzer`** (untuk pelengkapan otomatis dan pemeriksaan kesalahan pada kode Rust).
- **DB Browser for SQLite** ([sqlitebrowser.org/dl](https://sqlitebrowser.org/dl/)) atau ekstensi **SQLite Viewer** di VS Code untuk memeriksa isi berkas `server/game.db`.
- SQLite dikompilasi bersama server melalui fitur `bundled` di `server/Cargo.toml`. Node.js tidak diperlukan.

---

## 2. Struktur Proyek

```text
25ti2103-alin/
├── migrations/
│   └── 01_init.sql           # Skema SQLite awal (buat 02_xxx.sql untuk pembaruan)
├── game_wasm/
│   ├── Cargo.toml
│   └── src/
│       ├── linalg.rs         # [AREA KERJA UTAMA] Implementasi dan uji unit Bab 3
│       └── lib.rs            # Engine GBA 240x160 (boleh dimodifikasi untuk tantangan)
├── server/
│   ├── Cargo.toml
│   └── src/
│       └── main.rs           # Backend Axum + koneksi SQLite (game.db)
├── public/
│   └── index.html            # Tampilan GBA responsif (Laptop & HP)
└── docs/
    ├── PANDUAN_INSTALASI.md           # Panduan instalasi (Windows, macOS, Linux)
    └── JOBSHEET_BAB3_VECTOR_VALLEY.docx  # Lembar kerja mahasiswa (kode, tangkapan layar, dan analisis)
```

---

## 3. Alur Kerja & Cara Menjalankan

> **Cara cepat (Windows):** klik dua kali **`tools\run_game.cmd`**. Skrip itu otomatis membangun WASM bila kode `game_wasm/` berubah, menjalankan server SQLite, lalu membuka `http://127.0.0.1:3000`. Tekan `Ctrl+C` di jendelanya untuk mematikan server.

### Langkah 0: Klon Starter Kit dari GitHub

```bash
git clone https://github.com/kyeiki/25ti2103-alin.git
cd 25ti2103-alin
```

### Langkah 1: Implementasikan dan Uji Fungsi Vektor (`cargo test`)

Buka `game_wasm/src/linalg.rs` dan lengkapi seluruh fungsi bertanda `todo!()`. Jalankan perintah berikut untuk menguji implementasimu.

```bash
cd game_wasm
cargo test
```

Pastikan seluruh uji unit berstatus **`ok`** sebelum melanjutkan.

### Langkah 2: Kompilasi ke WebAssembly

Kompilasi kode Rust ke folder `public/pkg`:

```bash
wasm-pack build --target web --out-dir ../public/pkg
```

*(Ulangi perintah ini setiap kali kamu mengubah kode di dalam folder `game_wasm/`).*

### Langkah 3: Jalankan Server dengan SQLite

```bash
cd ../server
cargo run
```

Buka **`http://localhost:3000`** di peramban laptop. Untuk mencoba tombol arah virtual di ponsel, akses alamat IP lokal laptop dari jaringan Wi-Fi yang sama.

Isi nama pengguna dan kata sandi akun uji, misalnya `uji-vector` dan `Vector-Uji-2026!`. Kedua kolom wajib diisi. SQLite menyimpan hash kata sandi yang dihasilkan dengan Argon2id. Klik **Simpan ke SQLite**, nyalakan ulang server, lalu login kembali dengan kredensial yang sama untuk memulai sesi baru dan memuat posisi terakhir.

---

## 4. Daftar Tugas Wajib (Sprint 1 - Bab 3)

### Bagian A: Implementasi Vektor (`game_wasm/src/linalg.rs`)

Lengkapi enam fungsi berikut sesuai materi Bab 3 buku Howard Anton:

1. `Vec2::dot` - Menghitung hasil kali titik (*dot product*) $\mathbf{u} \cdot \mathbf{v}$.
2. `Vec2::norm` - Menghitung norma Euclidean $\|\mathbf{v}\|$.
3. `Vec2::normalize` - Menghasilkan vektor satuan $\frac{\mathbf{v}}{\|\mathbf{v}\|}$ (kembalikan `(0, 0)` jika norma vektor $< 10^{-6}$).
4. `Vec2::project_onto` - Menghitung proyeksi ortogonal $\text{proj}_{\mathbf{a}}\mathbf{u} = \frac{\mathbf{u} \cdot \mathbf{a}}{\|\mathbf{a}\|^2}\mathbf{a}$.
5. `Vec2::slide_along_wall` - Menghitung vektor kecepatan sejajar dinding dengan mengurangi komponen yang sejajar dengan vektor normal dinding ($\mathbf{v} - \text{proj}_{\mathbf{n}}\mathbf{v}$).
6. `trainer_can_see` - Menentukan apakah pemain berada dalam jangkauan dan sudut pandang Trainer. Gunakan norma vektor untuk jarak dan hasil kali titik untuk memperoleh $\cos\theta$.

Di lantai es (tile 2), pemain mempertahankan kecepatan saat tombol arah dilepas. Saat tombol arah ditekan, kecepatan diinterpolasi menuju nilai target.

### Bagian B: Pembaruan Skema SQLite (`migrations/` & `server/`)

1. Buat berkas migrasi baru `migrations/02_add_stats.sql` untuk menambahkan minimal **1 kolom baru** di tabel `player_saves` (contoh: `spotted_count INTEGER DEFAULT 0` untuk mencatat berapa kali pemain terdeteksi oleh Trainer, atau `distance_walked REAL DEFAULT 0.0`).
2. Perbarui `server/src/main.rs` dan `public/index.html` agar nilai kolom baru ikut disimpan saat tombol **Simpan ke SQLite** ditekan dan dimuat kembali saat pengguna login kembali.

---

## 5. Tantangan Modifikasi Vektor (Pilih Minimal 1)

Modifikasi `game_wasm/src/lib.rs` (dan/atau `public/index.html`) dengan menambahkan minimal **satu** fitur gameplay baru berbasis konsep vektor:

* **Opsi 1 - Wind Zone / Arus Sungai:** Tambahkan *tile* baru (`3`) pada `MAP` yang memberikan vektor gaya dorong konstan $\mathbf{w} = (w_x, w_y)$ ke kecepatan pemain setiap frame.
* **Opsi 2 - NPC Trainer Patroli:** Buat NPC Trainer bergerak bolak-balik antara dua posisi $\mathbf{p}_1$ dan $\mathbf{p}_2$, lalu perbarui `trainer_dir` secara dinamis mengikuti vektor satuan arah geraknya.
* **Opsi 3 - Custom Map & Obstacle:** Rancang ulang `MAP` menjadi puzzle lantai es (momentum dan interpolasi kecepatan) yang memuat rintangan dinding (proyeksi ortogonal) dan minimal dua NPC Trainer yang memiliki sudut pandang berbeda.
* **Opsi 4 - Visualisasi Vektor / Sprite AI (Bonus):** Ganti kotak warna dengan *spritesheet* 16×16 yang dibuat dengan AI, atau gambar garis vektor arah hadap Trainer langsung di *framebuffer*.

---

## 6. Rubrik Penilaian (Microsoft Teams)

Penilaian dilakukan melalui **Microsoft Teams (Assignments)** berdasarkan 4 komponen berikut:

| Kriteria | Bobot | Indikator Penilaian |
| --- | --- | --- |
| **Kebenaran Matematika (`linalg.rs`)** | **40%** | Seluruh uji unit lulus saat `cargo test` dijalankan dengan kode pengujian asli. Rumus sesuai dengan Bab 3 buku Howard Anton. |
| **Fungsionalitas Game (WASM)** | **20%** | Game berhasil dikompilasi ke WASM, karakter bergerak mulus dan meluncur di lantai es, serta tanda `!` muncul saat Trainer mendeteksi pemain. |
| **Pembaruan dan Persistensi SQLite** | **20%** | Berkas migrasi baru valid. Hash kata sandi dan nilai kolom baru tersimpan di `game.db`. Progres dapat dimuat setelah server dinyalakan ulang dan pengguna login kembali. |
| **Modifikasi Kreatif Berbasis Vektor** | **20%** | Minimal satu modifikasi berfungsi dan konsep vektornya dijelaskan di `README.md` serta lembar kerja mahasiswa. |

---

## 7. Ketentuan Pengumpulan (Microsoft Teams)

Pengumpulan dan penilaian tugas dilakukan melalui **Microsoft Teams (tab Assignments)** *(tidak menggunakan GitHub Classroom ataupun Pull Request ke repositori kelas)*.

Unggah hasil pekerjaanmu pada penugasan di **Microsoft Teams** dengan menyertakan:

1. **Arsip proyek kode sumber** (`.zip` berisi `game_wasm/`, `server/`, `public/`, `migrations/`, dan `README.md`). **Kecualikan folder `game_wasm/target/` dan `server/target/`** agar arsip lebih kecil. *(Opsional: kamu boleh mencantumkan tautan repositori GitHub pribadimu di catatan pengumpulan MS Teams atau Jobsheet jika menyimpan arsip kode di GitHub.)*
2. **Berkas `server/game.db`** hasil pengujianmu sendiri di dalam paket pengumpulan (berisi minimal satu akun dengan nama atau NIM-mu, serta kolom baru hasil migrasi SQLite). *(Catatan: apabila kamu juga meng-commit ke Git pribadi, file `.db` ada di `.gitignore`, sehingga perlu ditambahkan eksplisit dengan `git add -f server/game.db`.)*
3. **Penjelasan singkat (3-5 kalimat)** di bagian bawah `README.md` (dan pada Isian 5.1 di Jobsheet) mengenai **modifikasi vektor** yang kamu buat.
4. **Berkas [`docs/JOBSHEET_BAB3_VECTOR_VALLEY.docx`](docs/JOBSHEET_BAB3_VECTOR_VALLEY.docx)** yang telah diisi lengkap (potongan kode, tangkapan layar yang menunjukkan terminal, peramban, dan isi `game.db`, serta jawaban analisis).

---

## 8. Penjelasan Modifikasi Vektor

Modifikasi yang saya pilih adalah **Opsi 1 - Wind Zone / Arus Sungai**. Saya menambahkan tile baru bernilai `3` pada `MAP` di `game_wasm/src/lib.rs`; saat pemain berada di atas tile tersebut, setiap frame kecepatannya ditambah dengan vektor dorongan konstan $\mathbf{w} = (0.5, 0.0)$. Operasi yang dipakai adalah penjumlahan vektor $\mathbf{v}_{\text{baru}} = \mathbf{v}_{\text{input}} + \mathbf{w}$, sehingga pemain akan terdorong ke kanan meskipun tidak menekan tombol arah. Zona angin digambar dengan warna hijau kebiruan agar mudah dibedakan dari rumput (tile 0), dinding (tile 1), dan lantai es (tile 2). Hasil pengujian menunjukkan pemain yang masuk ke zona angin langsung bergerak ke kanan dan tetap dapat melawan arus dengan menekan tombol kiri.

---

## 9. Aset Grafis (Bonus)

Karakter pemain tidak lagi digambar sebagai kotak merah. Model sheet di `assets/player_model_sheet.jpg` dipotong otomatis menjadi atlas `assets/player_atlas.png` berisi **4 arah hadap × 2 frame jalan** berukuran **16×32 piksel**, lalu dipetakan ke palet 12 warna agar tetap tajam pada layar 240×160. Pipeline-nya membuang latar ungu, merata-ratakan warna hanya dari piksel karakter (bukan campuran latar), lalu membuat siluet biner: lubang kecil ditutup dan bintik noise dibuang sehingga rumput tidak menembus badan sprite. Skrip `tools/build_player_sprite.py` menghasilkan atlas tersebut sekaligus berkas RGBA mentah `game_wasm/src/player_sprite.bin` (8 frame 16×32, urut kiri ke kanan, stride 16 px) yang di-embed ke WebAssembly dengan `include_bytes!`. Di `game_wasm/src/lib.rs`, sprite digambar per piksel dengan transparansi, arah hadap mengikuti tombol terakhir, dan frame berganti setiap 8 _tick_ saat pemain bergerak (frame diam memakai pose pertama). Urutan frame pada atlas: `down-0, down-1, left-0, left-1, right-0, right-1, up-0, up-1`. Untuk mengubah grafis, buka `assets/player_atlas.png` di Aseprite (tiap frame 16×32), ekspor ulang sebagai PNG, lalu jalankan `python tools/build_player_sprite.py --from-atlas --src assets/player_atlas.png` dan `wasm-pack build --target web --out-dir ../public/pkg` dari folder `game_wasm/`. Jika menyunting model sheet besar, jalankan `python tools/build_player_sprite.py` tanpa `--from-atlas` agar dipotong ulang otomatis.

Edit manual juga bisa memakai **LibreSprite** (gratis): jalankan `tools/open_player_atlas.cmd` untuk membuka atlas, sunting tiap frame 16×32, simpan (`Ctrl+S`), tutup LibreSprite, lalu klik dua kali `tools/apply_player_atlas.cmd`. Skrip itu memilih sumber terbaru secara otomatis: `assets/player_atlas.png` atau delapan berkas `assets/player_atlas1..8.png` (kalau kamu mengedit per frame), lalu membuat ulang `player_sprite.bin`, menyegarkan kembali kedelapan berkas frame, dan mem-build WASM. Catatan: plugin `aseprite-ai-artist` **tidak kompatibel dengan LibreSprite** karena plugin itu membutuhkan Aseprite 1.3+ (extension, WebSocket, dan `--script-param`), sedangkan LibreSprite memakai mesin skrip JavaScript dan tidak punya API extension tersebut.
