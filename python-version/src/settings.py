"""
settings.py
Satu sumber kebenaran untuk semua konfigurasi & konstanta game.
"""

import os

# ----- Path dasar -----
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")

# ----- Window -----
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 600
FPS = 60
WINDOW_TITLE = "Pong - Modern Edition"

# ----- Warna (RGB) -----
COLOR_BG = (18, 18, 24)
COLOR_FG = (235, 235, 245)
COLOR_ACCENT = (90, 200, 250)
COLOR_ACCENT_DIM = (60, 120, 150)
COLOR_MUTED = (110, 110, 125)
COLOR_WARN = (250, 110, 110)

# ----- Paddle -----
PADDLE_WIDTH = 14
PADDLE_HEIGHT = 100
PADDLE_SPEED = 7
PADDLE_MARGIN = 40  # jarak paddle dari tepi layar

# ----- Ball -----
BALL_RADIUS = 9
BALL_START_SPEED = 6.0
BALL_SPEEDUP = 1.05      # ball makin cepat tiap kali kena paddle
BALL_MAX_SPEED = 16.0
TRAIL_LENGTH = 10

# ----- Score -----
WINNING_SCORE = 10

# ----- Kontrol -----
P1_UP = "w"
P1_DOWN = "s"
P2_UP = "up"
P2_DOWN = "down"

# ----- AI Difficulty -----
# speed_mult    : pengali kecepatan paddle AI
# reaction_ms   : jeda reaksi AI (semakin besar semakin lambat bereaksi)
# error_margin  : seberapa jauh AI meleset memprediksi posisi bola (px)
AI_DIFFICULTIES = {
    "EASY":   {"speed_mult": 0.55, "reaction_ms": 220, "error_margin": 55},
    "NORMAL": {"speed_mult": 0.75, "reaction_ms": 120, "error_margin": 28},
    "HARD":   {"speed_mult": 0.95, "reaction_ms": 40,  "error_margin": 10},
}

# ----- Game modes -----
MODE_SINGLE = "SINGLE"
MODE_MULTI = "MULTI"

# ----- Countdown -----
COUNTDOWN_SECONDS = 3

# ----- Screen shake -----
SHAKE_DURATION_MS = 220
SHAKE_MAGNITUDE = 8
