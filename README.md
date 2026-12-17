# Belka HD Helper

Отдельное Android-приложение-помощник
для карточной игры Белка.

## Возможности

- Поддержка колоды из 32 карт.
- Распознавание карт по изображениям.
- Учёт уже сыгранных карт.
- Определение оставшихся карт.
- Подготовка игровых подсказок.
- Автоматическая сборка Android APK.

## Технологии

- Python 3.11
- Kivy
- Buildozer
- OpenCV (планируется)

## Структура проекта

```text
Belka-HD-Android/
├── main.py
├── belka_core.py
├── card_recognition.py
├── split_cards.py
├── buildozer.spec
├── README.md
├── assets/
│   └── card_templates/
└── .github/
    └── workflows/
        └── android-apk.yml
```

## Сборка APK

Сборка выполняется автоматически
через GitHub Actions.

1. Открой вкладку Actions.
2. Выбери Build Belka HD APK.
3. Нажми Run workflow.
4. Дождись завершения сборки.
5. Скачай APK из Artifacts.

## Статус проекта

Разработка продолжается.

Версия: 0.1.0
