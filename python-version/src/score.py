"""
score.py
Class Score menyimpan dan menggambar skor untuk satu pemain.
"""

from utils import draw_text
from settings import COLOR_FG, SCREEN_HEIGHT


class Score:
    def __init__(self, label, x):
        self.label = label
        self.x = x
        self.value = 0

    def add_point(self):
        self.value += 1

    def reset(self):
        self.value = 0

    def draw(self, surface):
        draw_text(surface, str(self.value), 48, self.x, 60, color=COLOR_FG, bold=True)
        draw_text(surface, self.label, 18, self.x, 95, color=COLOR_FG)
