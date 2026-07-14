"""
ai.py
Class AI mengontrol sebuah Paddle agar mengikuti bola secara otomatis,
dengan tingkat kesulitan yang bisa diatur (EASY / NORMAL / HARD).

AI sengaja dibuat TIDAK sempurna:
- reaction_ms   -> AI hanya "melihat ulang" posisi bola setiap sekian ms,
                   bukan setiap frame, sehingga terasa ada jeda reaksi.
- error_margin  -> AI menargetkan posisi yang sedikit meleset dari bola.
- speed_mult    -> AI punya batas kecepatan lebih rendah dari paddle player.
"""

import random

from settings import AI_DIFFICULTIES, PADDLE_SPEED


class AI:
    def __init__(self, paddle, difficulty="NORMAL"):
        self.paddle = paddle
        self.set_difficulty(difficulty)
        self.target_y = paddle.rect.centery
        self.time_since_reaction = 0

    def set_difficulty(self, difficulty):
        self.difficulty = difficulty
        settings = AI_DIFFICULTIES[difficulty]
        self.speed_mult = settings["speed_mult"]
        self.reaction_ms = settings["reaction_ms"]
        self.error_margin = settings["error_margin"]
        self.paddle.speed = PADDLE_SPEED * self.speed_mult

    def update(self, ball, dt_ms):
        """dt_ms = waktu (ms) sejak frame sebelumnya, dipakai untuk timer reaksi."""
        self.time_since_reaction += dt_ms

        # AI hanya memperbarui "targetnya" setelah reaction_ms terlewati,
        # bukan setiap frame -> inilah yang membuat AI terasa manusiawi.
        if self.time_since_reaction >= self.reaction_ms:
            self.time_since_reaction = 0
            error = random.uniform(-self.error_margin, self.error_margin)
            self.target_y = ball.y + error

        # Gerakkan paddle menuju target_y
        if self.paddle.center_y < self.target_y - 5:
            self.paddle.move(1)
        elif self.paddle.center_y > self.target_y + 5:
            self.paddle.move(-1)
        else:
            self.paddle.move(0)
