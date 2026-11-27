# GREEN AI ASSISTANT 3.0

Aplikasi belajar Android berbasis Kivy. Pengguna dapat mengetik soal atau memilih foto soal. Backend mengirimkannya ke Gemini API dengan Google Search grounding, lalu mengembalikan jawaban dan referensi.

## Isi proyek
- `main.py`: aplikasi Android Kivy.
- `buildozer.spec`: konfigurasi APK.
- `backend/server.py`: backend Flask; API key hanya disimpan di server.
- `backend/requirements.txt`: dependensi backend.
- `render.yaml`: konfigurasi deploy backend Render.
- `.github/workflows/android.yml`: build APK di GitHub Actions.

## Langkah A — Buat backend
1. Buat akun/masuk ke GitHub dan unggah seluruh isi folder proyek ke repository.
2. Buat API key Gemini melalui Google AI Studio. Periksa syarat usia, ketersediaan, batas gratis, dan ketentuan penagihan. Jika belum memenuhi syarat, minta orang tua/wali mengelola akun dan kunci API. Jangan membagikan kunci API.
3. Di Render, buat Web Service dari repository GitHub ini. Root Directory: `backend`; Build Command: `pip install -r requirements.txt`; Start Command: `gunicorn server:app`.
4. Tambahkan environment variable `GEMINI_API_KEY` di pengaturan Render. Isi dengan API key rahasia. Jangan menulisnya di `main.py`, GitHub, atau chat.
5. Deploy. Buka `https://ALAMAT-RENDER/health`; hasil yang benar memuat `{"status":"ok",...}`.

Alternatif: gunakan konfigurasi `render.yaml` melalui Blueprint, lalu tetap isi `GEMINI_API_KEY` sebagai secret di dashboard Render.

## Langkah B — Hubungkan aplikasi ke backend
1. Buka `main.py`.
2. Cari `API_URL`.
3. Ganti dengan alamat backend milikmu, berakhiran `/ask`, misalnya `https://nama-layanan.onrender.com/ask`.
4. Simpan.

## Langkah C — Build APK hanya dengan HP
1. Buat repository GitHub baru, misalnya `green-ai-assistant`.
2. Unggah semua file dan folder proyek dengan nama serta struktur yang sama. Pastikan `.github/workflows/android.yml` ikut terunggah.
3. Pastikan branch utama bernama `main`.
4. Buka tab Actions pada repository GitHub dan aktifkan Actions jika diminta.
5. Pilih workflow `Build GREEN AI ASSISTANT APK`, lalu tekan `Run workflow`. Push perubahan ke `main` juga akan memulai build.
6. Tunggu sampai workflow selesai dengan tanda hijau.
7. Buka hasil workflow, cari bagian Artifacts, lalu unduh `green-ai-assistant-apk`.
8. Ekstrak ZIP artifact di HP, buka file APK, lalu izinkan pemasangan dari sumber tersebut jika Android memintanya.

Build pertama bisa memakan waktu karena SDK/NDK Android perlu disiapkan. Dokumentasi Buildozer menjelaskan bahwa toolchain Android berjalan di Linux/macOS; GitHub Actions menyediakan mesin Linux cloud sehingga HP hanya dipakai untuk mengelola repository dan mengunduh hasil.

## Langkah D — Uji aplikasi
- Buka aplikasi dan ketik pertanyaan latihan.
- Atau pilih foto soal yang jelas.
- Tekan ANALISIS SOAL.
- Pastikan jawaban dan daftar referensi tampil.
- Backend harus aktif dan HP harus terhubung ke internet.

## Catatan penting
- Gemini API dapat memiliki batas penggunaan dan biaya bergantung akun/model/kuota. Periksa dashboard penggunaan sebelum dipakai banyak.
- Jangan publikasikan `GEMINI_API_KEY`.
- Backend contoh ini memiliki pembatas permintaan sederhana; untuk aplikasi publik, tambahkan autentikasi, rate limiting terkelola, dan pemantauan biaya.
- Model default dapat diganti melalui environment variable `GEMINI_MODEL` jika model tersebut tidak tersedia di akunmu.
- Foto dikirim ke backend dan layanan AI untuk dianalisis. Jangan unggah foto yang berisi informasi pribadi.
- Aplikasi ini dibuat untuk belajar dan latihan, bukan untuk melewati aturan atau pengamanan ujian.
