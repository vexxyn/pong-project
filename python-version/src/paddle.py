"""
paddle.py
Class Paddle merepresentasikan satu paddle (milik Player 1, Player 2, atau AI).
Bertanggung jawab hanya untuk posisi, gerakan, dan menggambar dirinya sendiri.
"""

import pygame

from settings import (
    PADDLE_WIDTH, PADDLE_HEIGHT, PADDLE_SPEED,
    SCREEN_HEIGHT, COLOR_FG,
)
from utils import clamp


class Paddle:
    def __init__(self, x, y, speed=PADDLE_SPEED, color=COLOR_FG):
        self.rect = pygame.Rect(x, y, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.speed = speed
        self.color = color
        self.direction = 0  # -1 = atas, 0 = diam, 1 = bawah

    def move(self, direction):
        """Set arah gerak paddle untuk frame ini. Dipanggil dari handle_events
        (untuk player) atau dari AI.update() (untuk AI)."""
        self.direction = clamp(direction, -1, 1)

    def update(self):
        """Menerapkan gerakan berdasarkan direction & speed, dan menahan
        paddle agar tidak keluar dari batas layar (atas/bawah)."""
        self.rect.y += self.direction * self.speed
        self.rect.y = clamp(self.rect.y, 0, SCREEN_HEIGHT - self.rect.height)

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=4)

    @property
    def center_y(self):
        return self.rect.centery
