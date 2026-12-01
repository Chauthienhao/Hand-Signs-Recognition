"""
gui/alphabet_chart.py
=====================
File này dùng để làm gì?
    Cửa sổ hiển thị bảng ký hiệu bảng chữ cái NNKH (ảnh assets/vsl_alphabet.png) để người dùng đối chiếu
    khi thử nhận diện / đánh vần. Cửa sổ độc lập (không chặn cửa sổ chính) nên có thể đặt cạnh camera.

Dữ liệu đi vào từ đâu?
    File ảnh assets/vsl_alphabet.png.

Dữ liệu được xử lý như thế nào?
    Mở ảnh một lần; khi đổi kích thước cửa sổ thì co giãn lại cho vừa khung, giữ tỉ lệ.

Kết quả trả về ở đâu?
    Hiển thị trên màn hình. Chỉ mở một cửa sổ tại một thời điểm.
"""
from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import messagebox
from typing import Optional

import customtkinter as ctk
from PIL import Image, ImageTk

from utils.logger import get_logger

logger = get_logger(__name__)

CHART_PATH = Path(__file__).resolve().parent.parent / "assets" / "vsl_alphabet.png"
NOTE = "Ảnh minh họa để tham khảo."

_window: Optional["AlphabetChartWindow"] = None


class AlphabetChartWindow(ctk.CTkToplevel):
    def __init__(self, master, image: Image.Image) -> None:
        super().__init__(master)
        self.title("Bảng ký hiệu chữ cái NNKH (tham khảo)")
        self.geometry("960x700")
        self.minsize(480, 360)
        self._image = image
        self._photo: Optional[ImageTk.PhotoImage] = None
        self._after_id: Optional[str] = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.holder = tk.Label(self, bg="white")
        self.holder.grid(row=0, column=0, sticky="nsew", padx=8, pady=(8, 4))
        ctk.CTkLabel(self, text=NOTE, text_color="gray60", wraplength=900, justify="left").grid(
            row=1, column=0, sticky="ew", padx=12, pady=(0, 8))
        self.holder.bind("<Configure>", self._on_resize)
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.after(120, self._render)
        self.after(150, self.lift)

    def _on_resize(self, _event=None) -> None:
        if self._after_id is not None:
            self.after_cancel(self._after_id)
        self._after_id = self.after(80, self._render)      # chờ người dùng ngừng kéo rồi mới vẽ lại

    def _render(self) -> None:
        self._after_id = None
        box_w, box_h = self.holder.winfo_width(), self.holder.winfo_height()
        if box_w < 50 or box_h < 50:
            return
        w, h = self._image.size
        scale = min(box_w / w, box_h / h)
        size = (max(1, int(w * scale)), max(1, int(h * scale)))
        self._photo = ImageTk.PhotoImage(self._image.resize(size, Image.LANCZOS))
        self.holder.configure(image=self._photo)

    def _close(self) -> None:
        global _window
        _window = None
        self.destroy()


def open_alphabet_chart(master) -> None:
    """Mở (hoặc đưa lên trên) cửa sổ bảng ký hiệu."""
    global _window
    if _window is not None:
        try:
            if _window.winfo_exists():
                _window.deiconify()
                _window.lift()
                return
        except tk.TclError:
            pass
        _window = None
    try:
        image = Image.open(CHART_PATH).convert("RGB")
    except (OSError, ValueError) as exc:
        logger.error("Cannot open alphabet chart %s: %s", CHART_PATH, exc)
        messagebox.showerror("Lỗi", f"Không mở được ảnh bảng ký hiệu:\n{CHART_PATH}\n{exc}")
        return
    _window = AlphabetChartWindow(master, image)
