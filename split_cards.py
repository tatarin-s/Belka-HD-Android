#!/usr/bin/env python3
"""Разрезает лист 4x8 карт в PNG-шаблоны для card_recognition.py.

Порядок строк: пики, червы, бубны, трефы.
В каждой строке: 7, 8, 9, 10, J, Q, K, A.
Запуск: python split_cards.py koloda.png
"""
import argparse
from pathlib import Path
from PIL import Image

SUITS = ("S", "H", "D", "C")
RANKS = ("7", "8", "9", "10", "J", "Q", "K", "A")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", help="Изображение колоды 4 ряда x 8 карт")
    parser.add_argument("--out", default="assets/card_templates")
    parser.add_argument("--inset", type=float, default=0.04)
    parser.add_argument("--corner-width", type=float, default=0.42)
    parser.add_argument("--corner-height", type=float, default=0.38)
    args = parser.parse_args()
    if not 0 <= args.inset < .2:
        parser.error("--inset должен быть от 0 до 0.2")
    sheet = Image.open(args.image).convert("RGB")
    width, height = sheet.size
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for row, suit in enumerate(SUITS):
        for col, rank in enumerate(RANKS):
            cw, ch = width / 8, height / 4
            left = round(col*cw + args.inset*cw)
            top = round(row*ch + args.inset*ch)
            right = round((col+1)*cw - args.inset*cw)
            bottom = round((row+1)*ch - args.inset*ch)
            card = sheet.crop((left, top, right, bottom))
            w, h = card.size
            corner = card.crop((0, 0, max(1, round(w*args.corner_width)),
                                max(1, round(h*args.corner_height))))
            corner.save(out / f"{suit}{rank}.png")
    print(f"Созданы шаблоны: {out} (32 файла). Проверьте каждый PNG.")


if __name__ == "__main__":
    main()
