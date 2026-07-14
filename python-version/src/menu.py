"""
menu.py
Class Menu generik: sebuah daftar opsi yang bisa dinavigasi dengan atas/bawah
dan dikonfirmasi dengan Enter. Dipakai ulang untuk Main Menu, Pause Menu,
Mode Select, Options, dan Winning Screen supaya tidak menulis kode yang sama
berkali-kali.
"""

import pygame

from settings import SCREEN_WIDTH, COLOR_FG, COLOR_ACCENT, COLOR_MUTED
from utils import draw_text


class Menu:
    def __init__(self, title, options, on_select_sound=None, on_move_sound=None):
        """
        title: teks judul menu (boleh None)
        options: list of tuple (label:str, value:any)
        """
        self.title = title
        self.options = options
        self.selected_index = 0
        self.on_select_sound = on_select_sound
        self.on_move_sound = on_move_sound

    def update(self):
        """Menu bersifat pasif; state hanya berubah lewat handle_key()."""
        pass

    def handle_key(self, key):
        """Mengembalikan value dari opsi terpilih jika ENTER ditekan,
        selain itu mengembalikan None."""
        if key == pygame.K_UP or key == pygame.K_w:
            self.selected_index = (self.selected_index - 1) % len(self.options)
            self._play(self.on_move_sound)
        elif key == pygame.K_DOWN or key == pygame.K_s:
            self.selected_index = (self.selected_index + 1) % len(self.options)
            self._play(self.on_move_sound)
        elif key == pygame.K_RETURN:
            self._play(self.on_select_sound)
            return self.options[self.selected_index][1]
        return None

    def _play(self, sound):
        if sound is not None:
            sound.play()

    def draw(self, surface, center_x=None, start_y=220, spacing=54,
              title_y=130, subtitle=None):
        center_x = center_x or SCREEN_WIDTH // 2

        if self.title:
            draw_text(surface, self.title, 46, center_x, title_y, color=COLOR_FG, bold=True)

        if subtitle:
            draw_text(surface, subtitle, 18, center_x, title_y + 40, color=COLOR_MUTED)

        for i, (label, _value) in enumerate(self.options):
            y = start_y + i * spacing
            is_selected = i == self.selected_index
            color = COLOR_ACCENT if is_selected else COLOR_FG
            text = f"> {label} <" if is_selected else label
            draw_text(surface, text, 30, center_x, y, color=color, bold=is_selected)
