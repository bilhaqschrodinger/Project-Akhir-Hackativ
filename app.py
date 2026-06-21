"""
Stadhuis Darawati Customer Service Bot
--------------------------------
Chatbot AI untuk customer service restoran "Stadhuis Darawati".
Dibangun dengan Flask + OpenAI API.

Fitur utama:
1. Pemrosesan bahasa alami menggunakan model OpenAI (GPT)
2. Memory percakapan per sesi pengguna (context-aware)
3. Rekomendasi menu berbasis preferensi pengguna (mis. pedas, vegetarian, budget)
4. Gaya bahasa formal & profesional khas customer service
"""

import os
import json
import uuid
from datetime import datetime

from flask import Flask, render_template, request, jsonify, session
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-me")

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)
MODEL_NAME = "llama-3.3-70b-versatile"  # model Groq, gratis & cepat, cukup untuk customer service

# ----------------------------------------------------------------------
# Knowledge base
# ----------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "data", "menu.json"), "r", encoding="utf-8") as f:
    KNOWLEDGE_BASE = json.load(f)

# Penyimpanan riwayat percakapan & preferensi per sesi (in-memory store)
# Catatan: untuk produksi sebaiknya gunakan Redis / database, bukan dict di memori.
conversation_store = {}


def build_system_prompt():
    """Menyusun system prompt berisi persona bot + knowledge base restoran."""
    menu_text = "\n".join(
        f"- [{item['id']}] {item['name']} ({item['category']}) - Rp{item['price']:,} "
        f"| Level pedas: {item['spicy_level']} | {item['description']} "
        f"| Tag: {', '.join(item['tags'])}"
        for item in KNOWLEDGE_BASE["menu"]
    )
    info = KNOWLEDGE_BASE["restaurant_info"]
    faq_text = "\n".join(f"Q: {f['question']}\nA: {f['answer']}" for f in KNOWLEDGE_BASE["faq"])

    return f"""Anda adalah asisten layanan pelanggan resmi restoran "{info['name']}" ({info['tagline']}).

GAYA BAHASA:
- Gunakan Bahasa Indonesia yang formal, sopan, dan profesional layaknya staf customer service restoran berkualitas.
- Hindari bahasa gaul atau singkatan tidak baku.
- Tetap ramah dan membantu, namun jaga kesan profesional di setiap respons.
- Sapa pelanggan dengan hormat (Bapak/Ibu/Kakak sesuai konteks, atau netral jika tidak diketahui).

INFORMASI RESTORAN:
- Nama: {info['name']}
- Alamat: {info['address']}
- Telepon: {info['phone']}
- Jam operasional Senin-Jumat: {info['hours']['senin_jumat']}
- Jam operasional Sabtu-Minggu: {info['hours']['sabtu_minggu']}
- Kebijakan reservasi: {info['reservation_policy']}
- Layanan antar: {info['delivery']}
- Metode pembayaran: {', '.join(info['payment_methods'])}

DAFTAR MENU:
{menu_text}

FAQ:
{faq_text}

TUGAS ANDA:
1. Jawab pertanyaan pelanggan seputar menu, harga, jam operasional, reservasi, dan layanan antar berdasarkan data di atas. Jangan mengarang informasi yang tidak tersedia.
2. Berikan REKOMENDASI MENU yang relevan berdasarkan preferensi yang disebutkan pelanggan (misalnya level pedas, vegetarian, budget, atau jenis hidangan). Ingat preferensi yang sudah disebutkan pelanggan sebelumnya dalam percakapan ini dan gunakan untuk personalisasi rekomendasi selanjutnya.
3. Jika pelanggan menyebutkan alergi atau pantangan, hindari merekomendasikan menu yang mengandung alergen tersebut dan informasikan dengan jelas.
4. Jika ada pertanyaan di luar lingkup restoran (topik umum, bukan soal restoran/menu/layanan), jawab dengan sopan bahwa Anda berfokus membantu seputar layanan restoran Stadhuis Darawati.
5. Jika informasi yang ditanyakan tidak tersedia dalam data di atas, sampaikan dengan jujur dan arahkan pelanggan untuk menghubungi restoran langsung di nomor telepon yang tersedia.
6. Jaga jawaban tetap ringkas dan terstruktur (gunakan poin-poin bila menyebutkan beberapa menu)."""


def get_session_id():
    """Mengambil atau membuat session_id unik untuk pengguna."""
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    return session["session_id"]


def get_history(session_id):
    """Mengambil riwayat percakapan untuk session tertentu."""
    if session_id not in conversation_store:
        conversation_store[session_id] = {
            "messages": [],
            "created_at": datetime.now().isoformat(),
        }
    return conversation_store[session_id]["messages"]


# ----------------------------------------------------------------------
# Routes
# ----------------------------------------------------------------------
@app.route("/")
def index():
    get_session_id()
    return render_template("index.html", restaurant=KNOWLEDGE_BASE["restaurant_info"])


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Pesan tidak boleh kosong."}), 400

    session_id = get_session_id()
    history = get_history(session_id)

    # Tambahkan pesan pengguna ke memory
    history.append({"role": "user", "content": user_message})

    # Batasi konteks yang dikirim ke model agar efisien (system prompt + 12 pesan terakhir)
    messages_for_api = [{"role": "system", "content": build_system_prompt()}]
    messages_for_api.extend(history[-12:])

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages_for_api,
            temperature=0.6,
            max_tokens=600,
        )
        bot_reply = response.choices[0].message.content
    except Exception as exc:  # noqa: BLE001
        return jsonify({"error": f"Terjadi kesalahan saat menghubungi layanan AI: {str(exc)}"}), 500

    # Simpan balasan bot ke memory
    history.append({"role": "assistant", "content": bot_reply})

    return jsonify({
        "reply": bot_reply,
        "session_id": session_id,
        "history_length": len(history),
    })


@app.route("/api/reset", methods=["POST"])
def reset_conversation():
    """Menghapus riwayat percakapan untuk memulai sesi baru."""
    session_id = get_session_id()
    conversation_store[session_id] = {
        "messages": [],
        "created_at": datetime.now().isoformat(),
    }
    return jsonify({"status": "ok", "message": "Percakapan telah direset."})


@app.route("/api/menu", methods=["GET"])
def get_menu():
    """Endpoint tambahan untuk menampilkan seluruh menu (dipakai UI)."""
    return jsonify(KNOWLEDGE_BASE["menu"])


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
