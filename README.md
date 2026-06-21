# Stadhuis Darawati — AI Customer Service Bot 🍽️

Chatbot AI berbasis **Flask** dan **OpenAI API** untuk layanan pelanggan restoran fiktif **Stadhuis Darawati**. Proyek ini dibuat sebagai *Final Project* untuk track **AI Productivity and AI API Integration for Developers** — Hacktiv8.

## 🎯 Use Case

**Customer Service Bot untuk Restoran (F&B)**

Bot ini membantu pelanggan dengan:
- Menjawab pertanyaan seputar menu, harga, dan deskripsi hidangan
- Memberikan informasi jam operasional, alamat, dan kontak restoran
- Menjelaskan kebijakan reservasi dan layanan antar
- Memberikan **rekomendasi menu yang dipersonalisasi** berdasarkan preferensi pelanggan (level pedas, vegetarian, alergi, budget, dll.)

## ⚙️ Parameter Kreatif

| Parameter | Pilihan |
|---|---|
| **Domain pengetahuan** | Restoran/F&B (menu, harga, jam operasional, reservasi) |
| **Gaya bahasa** | Formal & profesional, khas staf customer service |
| **Memory** | Bot mengingat konteks percakapan dalam satu sesi (preferensi yang disebutkan sebelumnya tetap diingat untuk rekomendasi lanjutan) |
| **Fitur tambahan** | Rekomendasi menu otomatis berbasis tag (pedas, vegetarian, alergen) |

## 🧠 Bagaimana AI Digunakan

Bot menggunakan model **Llama 3.3 70B** yang dilayani melalui **Groq API** (`llama-3.3-70b-versatile`), diakses lewat SDK resmi `openai` yang diarahkan ke endpoint Groq (`https://api.groq.com/openai/v1`) karena API Groq bersifat OpenAI-compatible. Groq dipilih karena menyediakan free tier tanpa kartu kredit dengan inferensi yang sangat cepat (LPU hardware). Pendekatan yang dipakai:

1. **System prompt dinamis** — knowledge base restoran (menu, info, FAQ) disuntikkan ke dalam system prompt setiap request, sehingga model menjawab berdasarkan data restoran yang sebenarnya, bukan mengarang.
2. **Conversation memory** — riwayat chat disimpan per sesi (`Flask session` + in-memory store) dan 12 pesan terakhir dikirim kembali ke model agar bot tetap mengingat konteks (misalnya pelanggan sudah bilang "saya tidak suka pedas" di awal, bot akan ingat ini saat memberi rekomendasi berikutnya).
3. **Guardrail topik** — system prompt mengarahkan bot untuk tetap fokus pada topik seputar restoran dan menolak dengan sopan jika ditanya hal di luar konteks.

## 🛠️ Tech Stack

- **Backend**: Python, Flask
- **AI Model**: Groq API — Llama 3.3 70B (`llama-3.3-70b-versatile`), diakses via SDK `openai` (OpenAI-compatible endpoint)
- **Frontend**: HTML, CSS, Vanilla JavaScript
- **Storage**: In-memory session store (untuk skala produksi disarankan migrasi ke Redis/database)

## 📁 Struktur Proyek

```
restobot/
├── app.py                 # Backend Flask + integrasi OpenAI API
├── requirements.txt        # Dependencies Python
├── .env.example             # Template environment variable
├── data/
│   └── menu.json            # Knowledge base: menu, info restoran, FAQ
├── templates/
│   └── index.html           # UI chat
└── static/
    ├── style.css             # Styling UI
    └── script.js             # Logika interaksi chat (fetch API, render bubble)
```

## 🚀 Cara Menjalankan

1. **Clone repositori dan masuk ke folder project**
   ```bash
   git clone <url-repo-anda>
   cd restobot
   ```

2. **Buat virtual environment (opsional tapi disarankan)**
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Konfigurasi API key**
   ```bash
   cp .env.example .env
   ```
   Lalu edit file `.env` dan isi `GROQ_API_KEY` dengan API key Groq Anda. Daftar gratis tanpa kartu kredit di https://console.groq.com/keys

5. **Jalankan aplikasi**
   ```bash
   python app.py
   ```

6. Buka browser ke `http://localhost:5000`

## 💬 Contoh Penggunaan

- "Apa rekomendasi menu pedas?"
- "Saya alergi kacang, menu apa yang aman untuk saya?"
- "Ada menu vegetarian dengan harga di bawah Rp30.000?"
- "Bagaimana cara reservasi untuk acara ulang tahun 10 orang?"
- "Jam berapa restoran buka hari Minggu?"

## 🔌 API Endpoints

| Method | Endpoint | Deskripsi |
|---|---|---|
| `GET` | `/` | Halaman utama UI chat |
| `POST` | `/api/chat` | Mengirim pesan ke bot, body: `{"message": "..."}` |
| `POST` | `/api/reset` | Mereset riwayat percakapan sesi saat ini |
| `GET` | `/api/menu` | Mengambil seluruh data menu dalam format JSON |

## 📌 Catatan Pengembangan Lanjutan

- Migrasi penyimpanan memory dari in-memory dict ke Redis untuk mendukung multi-instance deployment
- Tambahkan autentikasi pelanggan untuk riwayat pemesanan yang persisten
- Integrasi dengan sistem POS untuk validasi ketersediaan menu real-time
- Tambahkan dukungan multi-bahasa (Inggris) untuk turis

---

Dibuat untuk Final Project Hacktiv8 — *AI Productivity and AI API Integration for Developers*
