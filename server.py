import os
import time
import base64
import mimetypes
from collections import defaultdict

import requests
from flask import Flask, request, jsonify

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # batas upload 8 MB

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"

# Pembatas sederhana per alamat IP. Untuk aplikasi publik, gunakan sistem rate-limit
# terkelola dan autentikasi tambahan.
request_times = defaultdict(list)
RATE_LIMIT = 12
RATE_WINDOW_SECONDS = 60


def allowed(ip):
    now = time.time()
    recent = [t for t in request_times[ip] if now - t < RATE_WINDOW_SECONDS]
    request_times[ip] = recent
    if len(recent) >= RATE_LIMIT:
        return False
    request_times[ip].append(now)
    return True


def collect_citations(obj):
    found = []
    if isinstance(obj, dict):
        annotations = obj.get("annotations", [])
        if isinstance(annotations, list):
            for ann in annotations:
                if isinstance(ann, dict) and ann.get("type") == "url_citation":
                    url = ann.get("url")
                    title = ann.get("title") or url
                    if url and not any(x["url"] == url for x in found):
                        found.append({"title": title, "url": url})
        for value in obj.values():
            found.extend(collect_citations(value))
    elif isinstance(obj, list):
        for value in obj:
            found.extend(collect_citations(value))

    unique = []
    seen = set()
    for item in found:
        if item["url"] not in seen:
            seen.add(item["url"])
            unique.append(item)
    return unique


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "Green AI Assistant backend"})


@app.post("/ask")
def ask():
    if not GEMINI_API_KEY:
        return jsonify({"error": "GEMINI_API_KEY belum dipasang di server."}), 500

    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "unknown").split(",")[0].strip()
    if not allowed(ip):
        return jsonify({"error": "Terlalu banyak permintaan. Tunggu sebentar lalu coba lagi."}), 429

    question = (request.form.get("question") or "").strip()
    image = request.files.get("image")

    if not question and not image:
        return jsonify({"error": "Kirim teks soal atau foto soal."}), 400

    prompt = (
        "Kamu adalah tutor belajar yang ramah untuk siswa kelas 10 SMA. "
        "Bantu memahami latihan atau tugas belajar. Gunakan bahasa Indonesia sederhana. "
        "Susun jawaban dengan format: (1) Jawaban inti, (2) Langkah pengerjaan "
        "secara berurutan jika soal membutuhkan hitungan, (3) Penjelasan mengapa "
        "jawaban itu benar, (4) Ringkasan konsep yang perlu diingat. "
        "Jika foto buram atau soal tidak lengkap, jelaskan bagian yang tidak terbaca "
        "dan jangan menebak. Gunakan Google Search untuk mencari referensi bila relevan. "
        "Jangan mengarang sumber atau kutipan."
    )

    content = [{"type": "text", "text": prompt + "\n\nSoal siswa:\n" + (question or "Tolong baca dan jelaskan soal pada gambar.")}]

    if image:
        mime_type = image.mimetype or mimetypes.guess_type(image.filename or "")[0] or "image/jpeg"
        if mime_type not in ("image/jpeg", "image/png", "image/webp", "image/heic", "image/heif"):
            return jsonify({"error": "Format foto harus JPG, PNG, WEBP, atau HEIC."}), 400

        image_bytes = image.read()
        if not image_bytes:
            return jsonify({"error": "File foto kosong."}), 400

        encoded = base64.b64encode(image_bytes).decode("ascii")
        content.append({
            "type": "image",
            "data": encoded,
            "mime_type": mime_type
        })

    payload = {
        "model": GEMINI_MODEL,
        "input": content,
        "tools": [{"type": "google_search"}]
    }

    try:
        api_response = requests.post(
            GEMINI_URL,
            headers={
                "x-goog-api-key": GEMINI_API_KEY,
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=100
        )
    except requests.RequestException:
        return jsonify({"error": "Server tidak dapat menghubungi layanan AI. Coba lagi nanti."}), 502

    if not api_response.ok:
        # Jangan kirim kunci atau header rahasia ke pengguna.
        return jsonify({
            "error": "Layanan AI menolak permintaan.",
            "detail": api_response.text[:700]
        }), api_response.status_code

    result = api_response.json()
    answer = result.get("output_text", "")

    if not answer:
        # Fallback untuk variasi struktur respons.
        pieces = []
        for step in result.get("steps", []):
            if step.get("type") == "model_output":
                for block in step.get("content", []):
                    if block.get("type") == "text" and block.get("text"):
                        pieces.append(block["text"])
        answer = "\n".join(pieces)

    if not answer:
        answer = "AI tidak mengembalikan teks jawaban. Coba kirim ulang soal."

    return jsonify({
        "answer": answer,
        "citations": collect_citations(result)
    })


@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "Ukuran foto terlalu besar. Pilih foto di bawah 8 MB."}), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)
