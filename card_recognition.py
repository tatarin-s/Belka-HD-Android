"""Шаблонное распознавание 32 карт. Нужны OpenCV, NumPy и PNG-шаблоны.

Шаблоны: assets/card_templates/S7.png ... CA.png.
Этот модуль не захватывает экран Android. Для этого отдельно требуется
Android MediaProjection и передача полученного кадра в CardRecognizer.
"""
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Sequence, Tuple, Union

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = None
    np = None

SUITS = ("S", "H", "D", "C")
RANKS = ("7", "8", "9", "10", "J", "Q", "K", "A")
VALID_CARDS = tuple(f"{s}{r}" for s in SUITS for r in RANKS)


@dataclass
class CardDetection:
    card: str
    confidence: float
    box: Optional[Tuple[int, int, int, int]] = None


class CardRecognizer:
    def __init__(self, templates_dir="assets/card_templates", threshold=0.72):
        if cv2 is None or np is None:
            raise RuntimeError("Установите OpenCV и NumPy для распознавания.")
        self.templates_dir = Path(templates_dir)
        self.threshold = float(threshold)
        self.templates = {}
        self.load_templates()

    @staticmethod
    def _image(source):
        if isinstance(source, (str, Path)):
            img = cv2.imread(str(source), cv2.IMREAD_COLOR)
            if img is None:
                raise ValueError(f"Не удалось открыть: {source}")
            return img
        if not isinstance(source, np.ndarray) or source.size == 0:
            raise ValueError("Ожидается путь или непустой numpy-массив.")
        if source.ndim == 2:
            return cv2.cvtColor(source, cv2.COLOR_GRAY2BGR)
        if source.ndim == 3 and source.shape[2] == 4:
            return cv2.cvtColor(source, cv2.COLOR_BGRA2BGR)
        if source.ndim == 3 and source.shape[2] == 3:
            return source.copy()
        raise ValueError("Неподдерживаемый формат кадра.")

    @staticmethod
    def _prepare(img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
        gray = cv2.resize(gray, (72, 100), interpolation=cv2.INTER_AREA)
        return cv2.equalizeHist(cv2.GaussianBlur(gray, (3, 3), 0))

    def load_templates(self):
        self.templates.clear()
        for card in VALID_CARDS:
            path = self.templates_dir / f"{card}.png"
            if path.is_file():
                img = cv2.imread(str(path), cv2.IMREAD_COLOR)
                if img is not None:
                    self.templates[card] = self._prepare(img)
        return len(self.templates)

    def recognize_card(self, source):
        if not self.templates:
            raise RuntimeError(f"Нет шаблонов в {self.templates_dir}")
        sample = self._prepare(self._image(source))
        scores = []
        for card, template in self.templates.items():
            score = cv2.matchTemplate(sample, template, cv2.TM_CCOEFF_NORMED)[0, 0]
            scores.append((float(score), card))
        score, card = max(scores)
        return CardDetection(card, score) if score >= self.threshold else None

    def scan_regions(self, source, regions: Sequence[Tuple[int, int, int, int]]):
        image = self._image(source)
        results = []
        for x, y, w, h in regions:
            crop = image[y:y+h, x:x+w]
            if crop.size:
                corner = crop[:max(1, int(h * .38)), :max(1, int(w * .42))]
                found = self.recognize_card(corner)
                if found:
                    found.box = (x, y, w, h)
                    results.append(found)
        return results
