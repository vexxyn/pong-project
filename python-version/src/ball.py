"""
ball.py
Class Ball mengatur posisi, kecepatan, pantulan, reset, dan efek trail bola.
"""

import random
import math
import pygame

from settings import (
    BALL_RADIUS, BALL_START_SPEED, BALL_SPEEDUP, BALL_MAX_SPEED,
    SCREEN_WIDTH, SCREEN_HEIGHT, TRAIL_LENGTH, COLOR_FG,
)


class Ball:
    def __init__(self):
        self.radius = BALL_RADIUS
        self.x = SCREEN_WIDTH / 2
        self.y = SCREEN_HEIGHT / 2
        self.vx = 0.0
        self.vy = 0.0
        self.speed = BALL_START_SPEED
        self.trail = []  # list posisi sebelumnya, untuk efek trail
        self.reset(direction=random.choice([-1, 1]))

    def reset(self, direction=1):
        """Menempatkan bola kembali ke tengah dan memberinya kecepatan awal
        ke arah `direction` (-1 = kiri, 1 = kanan) dengan sudut acak ringan."""
        self.x = SCREEN_WIDTH / 2
        self.y = SCREEN_HEIGHT / 2
        self.speed = BALL_START_SPEED
        self.trail.clear()

        # Sudut acak antara -35 dan 35 derajat supaya bola tidak selalu
        # bergerak lurus horizontal (lebih menarik)
        angle = math.radians(random.uniform(-35, 35))
        self.vx = math.cos(angle) * self.speed * direction
        self.vy = math.sin(angle) * self.speed

    def move(self):
        """Update posisi bola berdasarkan kecepatannya, dan simpan jejak
        posisi lama untuk efek trail."""
        self.trail.append((self.x, self.y))
        if len(self.trail) > TRAIL_LENGTH:
            self.trail.pop(0)

        self.x += self.vx
        self.y += self.vy

    def bounce_wall(self):
        """Memantulkan bola dari dinding atas/bawah."""
        if self.y - self.radius <= 0:
            self.y = self.radius
            self.vy *= -1
        elif self.y + self.radius >= SCREEN_HEIGHT:
            self.y = SCREEN_HEIGHT - self.radius
            self.vy *= -1

    def bounce_paddle(self, paddle_rect):
        """Memantulkan bola dari paddle. Sudut pantul bergantung pada di
        bagian mana bola mengenai paddle (mirip Pong klasik/Breakout):
        kena di tengah paddle -> pantul lurus, kena di ujung -> pantul tajam."""
        relative_intersect = (self.y - paddle_rect.centery) / (paddle_rect.height / 2)
        relative_intersect = max(-1, min(1, relative_intersect))
        bounce_angle = relative_intersect * math.radians(60)  # maks 60 derajat

        # Tentukan arah horizontal baru (kebalikan dari arah sebelumnya)
        direction = 1 if self.vx < 0 else -1

        # Tambah sedikit kecepatan setiap kali memantul agar makin menantang
        self.speed = min(self.speed * BALL_SPEEDUP, BALL_MAX_SPEED)

        self.vx = math.cos(bounce_angle) * self.speed * direction
        self.vy = math.sin(bounce_angle) * self.speed

    def get_rect(self):
        return pygame.Rect(
            self.x - self.radius, self.y - self.radius,
            self.radius * 2, self.radius * 2,
        )

    def draw(self, surface):
        # Gambar trail (jejak) dengan lingkaran yang makin kecil & redup
        n = len(self.trail)
        for i, (tx, ty) in enumerate(self.trail):
            fade = (i + 1) / (n + 1)  # 0 (lama) -> 1 (baru)
            radius = max(1, int(self.radius * fade * 0.8))
            alpha = int(120 * fade)
            trail_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (*COLOR_FG, alpha), (radius, radius), radius)
            surface.blit(trail_surf, (tx - radius, ty - radius))

        pygame.draw.circle(surface, COLOR_FG, (int(self.x), int(self.y)), self.radius)
