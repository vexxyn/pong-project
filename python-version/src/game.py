"""
game.py
Class Game adalah "otak" dari seluruh aplikasi. Ia mengatur:
- game loop (handle_events -> update -> render)
- state machine (menu, pilih mode, pilih difficulty, countdown, main, pause, menang)
- semua objek game (paddle, ball, ai, score)
- suara dan efek visual (screen shake)
"""

import random
import sys

import pygame

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WINDOW_TITLE, COLOR_BG, COLOR_FG,
    COLOR_MUTED, COLOR_ACCENT, PADDLE_WIDTH, PADDLE_MARGIN, PADDLE_SPEED,
    WINNING_SCORE, MODE_SINGLE, MODE_MULTI, COUNTDOWN_SECONDS,
    SHAKE_DURATION_MS, SHAKE_MAGNITUDE, P1_UP, P1_DOWN, P2_UP, P2_DOWN,
)
from paddle import Paddle
from ball import Ball
from ai import AI
from score import Score
from menu import Menu
from utils import draw_text, load_sound, play_sound

# ----- Nama-nama state game -----
STATE_MENU = "MENU"
STATE_MODE_SELECT = "MODE_SELECT"
STATE_DIFFICULTY_SELECT = "DIFFICULTY_SELECT"
STATE_OPTIONS = "OPTIONS"
STATE_COUNTDOWN = "COUNTDOWN"
STATE_PLAYING = "PLAYING"
STATE_PAUSED = "PAUSED"
STATE_GAME_OVER = "GAME_OVER"


class Game:
    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            print("[warning] Audio device tidak tersedia, game berjalan tanpa suara.")

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        # Surface terpisah untuk menggambar dunia game, supaya bisa
        # digeser sedikit saat screen shake tanpa mengganggu UI lain.
        self.world_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

        # ----- Suara -----
        self.sfx_hit = load_sound("hit.wav")
        self.sfx_wall = load_sound("wall.wav")
        self.sfx_score = load_sound("score.wav")
        self.sfx_menu_move = load_sound("menu_move.wav")
        self.sfx_menu_select = load_sound("menu_select.wav")
        self.sfx_win = load_sound("win.wav")
        self.sfx_countdown = load_sound("countdown.wav")

        # ----- State -----
        self.state = STATE_MENU
        self.mode = MODE_SINGLE
        self.difficulty = "NORMAL"

        # ----- Screen shake -----
        self.shake_timer = 0
        self.shake_offset = (0, 0)

        # ----- Countdown -----
        self.countdown_value = COUNTDOWN_SECONDS
        self.countdown_timer_ms = 0

        # ----- Objek gameplay (dibuat ulang tiap kali match baru dimulai) -----
        self.left_paddle = None
        self.right_paddle = None
        self.ball = None
        self.ai = None
        self.score_left = None
        self.score_right = None
        self.last_scorer = None  # untuk menentukan arah bola saat reset

        # ----- Menu -----
        self.main_menu = Menu(
            WINDOW_TITLE,
            [("Play", "play"), ("Mode", "mode"), ("Options", "options"), ("Exit", "exit")],
            on_select_sound=self.sfx_menu_select, on_move_sound=self.sfx_menu_move,
        )
        self.mode_menu = Menu(
            "Select Mode",
            [("Single Player", MODE_SINGLE), ("Local Multiplayer", MODE_MULTI), ("Back", "back")],
            on_select_sound=self.sfx_menu_select, on_move_sound=self.sfx_menu_move,
        )
        self.difficulty_menu = Menu(
            "AI Difficulty",
            [("Easy", "EASY"), ("Normal", "NORMAL"), ("Hard", "HARD"), ("Back", "back")],
            on_select_sound=self.sfx_menu_select, on_move_sound=self.sfx_menu_move,
        )
        self.pause_menu = Menu(
            "Paused",
            [("Resume", "resume"), ("Restart", "restart"), ("Main Menu", "menu")],
            on_select_sound=self.sfx_menu_select, on_move_sound=self.sfx_menu_move,
        )
        self.win_menu = Menu(
            None,
            [("Play Again", "again"), ("Main Menu", "menu")],
            on_select_sound=self.sfx_menu_select, on_move_sound=self.sfx_menu_move,
        )

    # ------------------------------------------------------------------
    # GAME LOOP
    # ------------------------------------------------------------------
    def run(self):
        while self.running:
            dt_ms = self.clock.tick(FPS)
            self.handle_events()
            self.update(dt_ms)
            self.render()
        self.quit()

    def quit(self):
        pygame.quit()
        sys.exit()

    # ------------------------------------------------------------------
    # SETUP MATCH
    # ------------------------------------------------------------------
    def start_new_match(self):
        """Membuat ulang semua objek gameplay untuk pertandingan baru."""
        left_x = PADDLE_MARGIN
        right_x = SCREEN_WIDTH - PADDLE_MARGIN - PADDLE_WIDTH
        mid_y = SCREEN_HEIGHT // 2 - 50

        self.left_paddle = Paddle(left_x, mid_y, speed=PADDLE_SPEED)
        self.right_paddle = Paddle(right_x, mid_y, speed=PADDLE_SPEED)
        self.ball = Ball()
        self.score_left = Score("PLAYER 1", SCREEN_WIDTH // 2 - 80)
        label_right = "AI" if self.mode == MODE_SINGLE else "PLAYER 2"
        self.score_right = Score(label_right, SCREEN_WIDTH // 2 + 80)

        if self.mode == MODE_SINGLE:
            self.ai = AI(self.right_paddle, difficulty=self.difficulty)
        else:
            self.ai = None

        self.last_scorer = None
        self.begin_countdown()

    def begin_countdown(self, direction=None):
        """Memulai hitung mundur sebelum bola bergerak. `direction` menentukan
        ke arah mana bola akan meluncur setelah countdown selesai."""
        self.state = STATE_COUNTDOWN
        self.countdown_value = COUNTDOWN_SECONDS
        self.countdown_timer_ms = 0
        serve_direction = direction if direction is not None else random.choice([-1, 1])
        self.ball.reset(direction=serve_direction)

    # ------------------------------------------------------------------
    # EVENTS
    # ------------------------------------------------------------------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key):
        if self.state == STATE_MENU:
            result = self.main_menu.handle_key(key)
            if result == "play":
                self.start_new_match()
            elif result == "mode":
                self.state = STATE_MODE_SELECT
            elif result == "options":
                if self.mode == MODE_SINGLE:
                    self.state = STATE_DIFFICULTY_SELECT
                else:
                    # Tidak ada opsi difficulty jika mode multiplayer
                    self.state = STATE_MODE_SELECT
            elif result == "exit":
                self.running = False

        elif self.state == STATE_MODE_SELECT:
            result = self.mode_menu.handle_key(key)
            if result == MODE_SINGLE:
                self.mode = MODE_SINGLE
                self.state = STATE_DIFFICULTY_SELECT
            elif result == MODE_MULTI:
                self.mode = MODE_MULTI
                self.state = STATE_MENU
            elif result == "back":
                self.state = STATE_MENU

        elif self.state == STATE_DIFFICULTY_SELECT:
            result = self.difficulty_menu.handle_key(key)
            if result in ("EASY", "NORMAL", "HARD"):
                self.difficulty = result
                self.state = STATE_MENU
            elif result == "back":
                self.state = STATE_MENU

        elif self.state == STATE_PLAYING:
            if key == pygame.K_ESCAPE:
                self.state = STATE_PAUSED

        elif self.state == STATE_PAUSED:
            if key == pygame.K_ESCAPE:
                self.state = STATE_PLAYING
                return
            result = self.pause_menu.handle_key(key)
            if result == "resume":
                self.state = STATE_PLAYING
            elif result == "restart":
                self.start_new_match()
            elif result == "menu":
                self.state = STATE_MENU

        elif self.state == STATE_GAME_OVER:
            result = self.win_menu.handle_key(key)
            if result == "again":
                self.start_new_match()
            elif result == "menu":
                self.state = STATE_MENU

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------
    def update(self, dt_ms):
        if self.state == STATE_COUNTDOWN:
            self.update_countdown(dt_ms)
        elif self.state == STATE_PLAYING:
            self.update_playing(dt_ms)

        if self.shake_timer > 0:
            self.shake_timer -= dt_ms
            self.shake_offset = (
                random.randint(-SHAKE_MAGNITUDE, SHAKE_MAGNITUDE),
                random.randint(-SHAKE_MAGNITUDE, SHAKE_MAGNITUDE),
            )
            if self.shake_timer <= 0:
                self.shake_offset = (0, 0)

    def update_countdown(self, dt_ms):
        self.countdown_timer_ms += dt_ms
        if self.countdown_timer_ms >= 1000:
            self.countdown_timer_ms = 0
            self.countdown_value -= 1
            play_sound(self.sfx_countdown, 0.5)
            if self.countdown_value <= 0:
                self.state = STATE_PLAYING

    def update_playing(self, dt_ms):
        # ----- Input Player 1 (selalu manusia) -----
        keys = pygame.key.get_pressed()
        p1_dir = 0
        if keys[pygame.K_w]:
            p1_dir -= 1
        if keys[pygame.K_s]:
            p1_dir += 1
        self.left_paddle.move(p1_dir)
        self.left_paddle.update()

        # ----- Input Player 2 atau AI -----
        if self.mode == MODE_MULTI:
            p2_dir = 0
            if keys[pygame.K_UP]:
                p2_dir -= 1
            if keys[pygame.K_DOWN]:
                p2_dir += 1
            self.right_paddle.move(p2_dir)
            self.right_paddle.update()
        else:
            self.ai.update(self.ball, dt_ms)
            self.right_paddle.update()

        # ----- Bola -----
        self.ball.move()
        vy_before = self.ball.vy
        self.ball.bounce_wall()
        if self.ball.vy != vy_before:
            play_sound(self.sfx_wall, 0.4)

        self.check_collision()
        self.check_score()

    def check_collision(self):
        ball_rect = self.ball.get_rect()

        # Bola hanya bisa memantul dari paddle kiri jika bergerak ke kiri,
        # dan dari paddle kanan jika bergerak ke kanan. Ini mencegah bug
        # "menempel" di paddle akibat collision terdeteksi berkali-kali.
        if self.ball.vx < 0 and ball_rect.colliderect(self.left_paddle.rect):
            self.ball.x = self.left_paddle.rect.right + self.ball.radius
            self.ball.bounce_paddle(self.left_paddle.rect)
            play_sound(self.sfx_hit, 0.5)
        elif self.ball.vx > 0 and ball_rect.colliderect(self.right_paddle.rect):
            self.ball.x = self.right_paddle.rect.left - self.ball.radius
            self.ball.bounce_paddle(self.right_paddle.rect)
            play_sound(self.sfx_hit, 0.5)

    def check_score(self):
        if self.ball.x + self.ball.radius < 0:
            self.score_right.add_point()
            self.last_scorer = "right"
            self.trigger_score_effects()
            self.check_winner()
        elif self.ball.x - self.ball.radius > SCREEN_WIDTH:
            self.score_left.add_point()
            self.last_scorer = "left"
            self.trigger_score_effects()
            self.check_winner()

    def trigger_score_effects(self):
        play_sound(self.sfx_score, 0.6)
        self.shake_timer = SHAKE_DURATION_MS

    def check_winner(self):
        if self.score_left.value >= WINNING_SCORE:
            self.state = STATE_GAME_OVER
            self.winner_label = self.score_left.label
            self.win_menu.selected_index = 0
            play_sound(self.sfx_win, 0.6)
        elif self.score_right.value >= WINNING_SCORE:
            self.state = STATE_GAME_OVER
            self.winner_label = self.score_right.label
            self.win_menu.selected_index = 0
            play_sound(self.sfx_win, 0.6)
        else:
            # Belum ada pemenang -> lanjut ke countdown untuk ronde berikutnya.
            # Bola diserve ke arah pemain yang baru saja kebobolan.
            direction = 1 if self.last_scorer == "left" else -1
            self.begin_countdown(direction=direction)

    # ------------------------------------------------------------------
    # RENDER
    # ------------------------------------------------------------------
    def render(self):
        self.world_surface.fill(COLOR_BG)

        if self.state == STATE_MENU:
            self.main_menu.draw(self.world_surface)
        elif self.state == STATE_MODE_SELECT:
            self.mode_menu.draw(self.world_surface)
        elif self.state == STATE_DIFFICULTY_SELECT:
            self.difficulty_menu.draw(self.world_surface)
        elif self.state in (STATE_COUNTDOWN, STATE_PLAYING, STATE_PAUSED):
            self.render_field()
            if self.state == STATE_COUNTDOWN:
                self.render_countdown()
            elif self.state == STATE_PAUSED:
                self.render_pause_overlay()
        elif self.state == STATE_GAME_OVER:
            self.render_field()
            self.render_game_over()

        # ----- Terapkan screen shake dengan menggambar world_surface
        # sedikit bergeser dari posisi normalnya ke layar utama -----
        self.screen.fill((0, 0, 0))
        self.screen.blit(self.world_surface, self.shake_offset)
        pygame.display.flip()

    def render_field(self):
        # Garis tengah putus-putus
        for y in range(0, SCREEN_HEIGHT, 24):
            pygame.draw.rect(self.world_surface, COLOR_MUTED,
                              (SCREEN_WIDTH // 2 - 2, y, 4, 12))

        self.left_paddle.draw(self.world_surface)
        self.right_paddle.draw(self.world_surface)
        self.ball.draw(self.world_surface)
        self.score_left.draw(self.world_surface)
        self.score_right.draw(self.world_surface)

    def render_countdown(self):
        text = str(self.countdown_value) if self.countdown_value > 0 else "GO!"
        draw_text(self.world_surface, text, 90, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40,
                  color=COLOR_ACCENT, bold=True)

    def render_pause_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.world_surface.blit(overlay, (0, 0))
        self.pause_menu.draw(self.world_surface, start_y=260)

    def render_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.world_surface.blit(overlay, (0, 0))

        human_won = self.winner_label in ("PLAYER 1", "PLAYER 2")
        title = "YOU WIN" if human_won and self.mode == MODE_SINGLE and self.winner_label == "PLAYER 1" else \
                ("GAME OVER" if self.mode == MODE_SINGLE else f"{self.winner_label} WINS")
        title_color = COLOR_ACCENT if "WIN" in title and "GAME OVER" not in title else COLOR_MUTED
        if self.mode == MODE_SINGLE and self.winner_label != "PLAYER 1":
            title_color = (250, 110, 110)

        draw_text(self.world_surface, title, 64, SCREEN_WIDTH // 2, 170,
                  color=title_color, bold=True)
        self.win_menu.draw(self.world_surface, start_y=300)
