"""
utils.py
Fungsi-fungsi bantu kecil yang dipakai di banyak file, supaya tidak
mengulang kode yang sama (DRY - Don't Repeat Yourself).
"""

import os
import pygame

from settings import FONTS_DIR, SOUNDS_DIR, COLOR_FG

_font_cache = {}


def get_font(size, bold=False):
    """Mengambil font dari cache, atau membuat & menyimpannya kalau belum ada.
    Menggunakan font default pygame (monospace-ish, bersih) supaya proyek
    tidak bergantung pada file font eksternal."""
    key = (size, bold)
    if key not in _font_cache:
        font = pygame.font.SysFont("arial", size, bold=bold)
        _font_cache[key] = font
    return _font_cache[key]


def draw_text(surface, text, size, x, y, color=COLOR_FG, bold=False, center=True):
    """Menggambar teks ke surface. Jika center=True, (x, y) adalah titik tengah teks."""
    font = get_font(size, bold=bold)
    rendered = font.render(text, True, color)
    rect = rendered.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(rendered, rect)
    return rect


def clamp(value, min_value, max_value):
    """Membatasi nilai agar tetap berada di antara min_value dan max_value."""
    return max(min_value, min(value, max_value))


def load_sound(filename):
    """Memuat file suara dengan aman. Jika file tidak ada atau mixer gagal
    diinisialisasi, kembalikan None supaya game tetap berjalan tanpa suara."""
    path = os.path.join(SOUNDS_DIR, filename)
    try:
        return pygame.mixer.Sound(path)
    except (pygame.error, FileNotFoundError):
        print(f"[warning] Tidak bisa memuat suara: {filename}")
        return None


def play_sound(sound, volume=1.0):
    """Memainkan sound jika tidak None."""
    if sound is not None:
        sound.set_volume(volume)
        sound.play()
