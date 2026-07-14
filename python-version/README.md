# Pong - Modern Edition

Game Pong klasik dengan tampilan modern, dibuat menggunakan Python & pygame-ce.

## Fitur

- Single Player (vs AI dengan 3 tingkat kesulitan) & Local Multiplayer
- Main Menu, Pause Menu, Winning Screen
- Countdown 3-2-1 sebelum tiap ronde
- Efek suara (pantul, skor, menu)
- Screen shake saat skor, trail pada bola
- First to 10 points menang

## Instalasi & Menjalankan

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

Jika folder `assets/sounds/` kosong, jalankan dulu:

```bash
python gen_sounds.py
```

(script ini men-generate efek suara sederhana secara prosedural, tanpa perlu file audio eksternal)

## Kontrol

| Aksi          | Player 1 | Player 2 |
|---------------|----------|----------|
| Atas          | W        | ↑        |
| Bawah         | S        | ↓        |
| Pause         | ESC      | ESC      |
| Konfirmasi    | ENTER    | ENTER    |

## Struktur Project

```
pong/
├── assets/
│   ├── images/
│   ├── sounds/
│   └── fonts/
├── src/
│   ├── main.py       # entry point
│   ├── game.py        # state machine & game loop
│   ├── paddle.py       # class Paddle
│   ├── ball.py        # class Ball (+ trail effect)
│   ├── ai.py          # class AI
│   ├── score.py        # class Score
│   ├── menu.py         # class Menu (dipakai ulang untuk semua menu)
│   ├── settings.py      # semua konstanta/konfigurasi
│   └── utils.py        # fungsi bantu (font, sound, dll)
├── gen_sounds.py       # generator efek suara prosedural
├── requirements.txt
└── README.md
```
