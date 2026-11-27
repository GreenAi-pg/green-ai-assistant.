__version__ = "3.0.0"

import os
import threading
import requests

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup

try:
    from plyer import filechooser
except Exception:
    filechooser = None

# GANTI dengan alamat backend setelah berhasil deploy di Render.
# Contoh: https://green-ai-backend.onrender.com/ask
API_URL = "https://GANTI-DENGAN-ALAMAT-BACKEND.onrender.com/ask"

BG = "#071C14"
PANEL = "#103B29"
GREEN = "#13B76A"
WHITE = "#FFFFFF"
MUTED = "#B8D5C6"


class GreenAI(App):
    def build(self):
        self.title = "GREEN AI ASSISTANT"
        self.selected_image = None
        self.last_answer = ""

        root = BoxLayout(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(10)
        )

        from kivy.core.window import Window
        Window.clearcolor = get_color_from_hex(BG)

        title = Label(
            text="[b]GREEN AI ASSISTANT[/b]",
            markup=True,
            font_size=dp(23),
            size_hint_y=None,
            height=dp(42),
            color=get_color_from_hex(WHITE)
        )
        subtitle = Label(
            text="Tutor belajar • Kelas 10 • Versi 3.0",
            font_size=dp(13),
            size_hint_y=None,
            height=dp(25),
            color=get_color_from_hex(MUTED)
        )

        self.question = TextInput(
            hint_text="Ketik soal atau pertanyaan di sini...",
            multiline=True,
            size_hint_y=None,
            height=dp(125),
            font_size=dp(16),
            padding=dp(10),
            background_color=get_color_from_hex(PANEL),
            foreground_color=get_color_from_hex(WHITE),
            cursor_color=get_color_from_hex(WHITE)
        )

        buttons = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(8)
        )
        self.photo_button = self.make_button("PILIH FOTO", self.pick_image)
        self.ask_button = self.make_button("ANALISIS SOAL", self.ask_ai)
        buttons.add_widget(self.photo_button)
        buttons.add_widget(self.ask_button)

        self.photo_status = Label(
            text="Belum ada foto dipilih",
            size_hint_y=None,
            height=dp(26),
            font_size=dp(12),
            color=get_color_from_hex(MUTED)
        )

        self.status = Label(
            text="Siap membantu belajar. Masukkan soal teks atau foto.",
            size_hint_y=None,
            height=dp(45),
            font_size=dp(13),
            color=get_color_from_hex(MUTED)
        )

        self.answer = Label(
            text="Jawaban dan pembahasan akan muncul di sini.",
            size_hint_y=None,
            halign="left",
            valign="top",
            font_size=dp(15),
            color=get_color_from_hex(WHITE)
        )
        self.answer.bind(
            width=lambda instance, width: setattr(instance, "text_size", (width, None)),
            texture_size=lambda instance, size: setattr(instance, "height", size[1] + dp(20))
        )

        answer_scroll = ScrollView()
        answer_scroll.add_widget(self.answer)

        root.add_widget(title)
        root.add_widget(subtitle)
        root.add_widget(self.question)
        root.add_widget(buttons)
        root.add_widget(self.photo_status)
        root.add_widget(self.status)
        root.add_widget(answer_scroll)

        footer = Label(
            text="Gunakan untuk belajar dan latihan. Periksa kembali sumber dan jawaban.",
            size_hint_y=None,
            height=dp(30),
            font_size=dp(10),
            color=get_color_from_hex(MUTED)
        )
        root.add_widget(footer)

        return root

    def make_button(self, text, callback):
        button = Button(
            text=text,
            font_size=dp(13),
            bold=True,
            color=get_color_from_hex(WHITE),
            background_normal="",
            background_down="",
            background_color=get_color_from_hex(GREEN)
        )
        button.bind(on_release=callback)
        return button

    def pick_image(self, *_):
        if filechooser is None:
            self.status.text = "Pemilih foto tidak tersedia. Pasang Plyer atau gunakan APK."
            return
        try:
            filechooser.open_file(
                on_selection=self.image_selected,
                filters=["*.png", "*.jpg", "*.jpeg", "*.webp"]
            )
        except Exception as exc:
            self.status.text = "Tidak bisa membuka galeri: " + str(exc)

    def image_selected(self, selection):
        if selection:
            self.selected_image = selection[0]
            self.photo_status.text = "Foto dipilih: " + os.path.basename(self.selected_image)

    def ask_ai(self, *_):
        question = self.question.text.strip()
        if not question and not self.selected_image:
            self.status.text = "Masukkan soal atau pilih foto terlebih dahulu."
            return

        if "GANTI-DENGAN-ALAMAT-BACKEND" in API_URL:
            self.status.text = "Alamat backend belum diatur. Ikuti README terlebih dahulu."
            return

        self.ask_button.disabled = True
        self.photo_button.disabled = True
        self.status.text = "Sedang membaca soal dan mencari referensi..."
        self.answer.text = ""

        threading.Thread(
            target=self.request_answer,
            args=(question, self.selected_image),
            daemon=True
        ).start()

    def request_answer(self, question, image_path):
        try:
            data = {"question": question}
            files = None

            if image_path:
                files = {
                    "image": (
                        os.path.basename(image_path),
                        open(image_path, "rb"),
                        "application/octet-stream"
                    )
                }

            try:
                response = requests.post(
                    API_URL,
                    data=data,
                    files=files,
                    timeout=120
                )
            finally:
                if files:
                    files["image"][1].close()

            response.raise_for_status()
            result = response.json()
            answer = result.get("answer", "AI tidak mengembalikan jawaban.")
            citations = result.get("citations", [])

            if citations:
                answer += "\n\nREFERENSI:\n"
                for item in citations[:8]:
                    title = item.get("title") or item.get("url") or "Sumber"
                    url = item.get("url", "")
                    answer += f"• {title}\n  {url}\n"

            Clock.schedule_once(
                lambda dt: self.show_result(answer), 0
            )

        except requests.exceptions.Timeout:
            Clock.schedule_once(
                lambda dt: self.show_error("Permintaan terlalu lama. Coba lagi dengan koneksi stabil."), 0
            )
        except requests.exceptions.RequestException as exc:
            Clock.schedule_once(
                lambda dt: self.show_error("Gagal terhubung ke server: " + str(exc)), 0
            )
        except Exception as exc:
            Clock.schedule_once(
                lambda dt: self.show_error("Terjadi kesalahan: " + str(exc)), 0
            )

    def show_result(self, answer):
        self.answer.text = answer
        self.status.text = "Selesai. Periksa referensi dan pahami langkahnya."
        self.ask_button.disabled = False
        self.photo_button.disabled = False

    def show_error(self, message):
        self.status.text = message
        self.ask_button.disabled = False
        self.photo_button.disabled = False


if __name__ == "__main__":
    GreenAI().run()
