# START HERE — Assistant Flow

> Быстрый старт за 5 минут. Полная документация: [README.md](README.md)

## Что это?

Мультимодальный Telegram-бот с поддержкой:
- Текста (GPT-4o)
- Голоса STT+STS (Whisper + TTS)
- Vision: анализ фото + генерация по тексту
- RAG: ответы по вашим документам

## Шаг 1 — API-ключи

**Telegram:** [@BotFather](https://t.me/BotFather) → `/newbot` → скопируйте токен

**OpenAI:** [platform.openai.com](https://platform.openai.com) → API Keys

*Для России без VPN:* [ProxyAPI](https://proxyapi.ru) → см. [PROXYAPI_SETUP.md](PROXYAPI_SETUP.md)

## Шаг 2 — Установка

```bash
python3 -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
brew install ffmpeg            # macOS (или apt install ffmpeg)
```

## Шаг 3 — Настройка

```bash
cp .env.example .env
# Отредактируйте .env — укажите TELEGRAM_BOT_TOKEN и OPENAI_API_KEY
```

Минимальный `.env`:
```env
TELEGRAM_BOT_TOKEN=ваш_токен
OPENAI_API_KEY=sk-ваш_ключ
USE_PROXYAPI=false
```

## Шаг 4 — Запуск

```bash
python main.py
```

## Шаг 5 — Использование

1. Найдите бота в Telegram → `/start`
2. Нажмите `/` — откроется меню команд
3. Выберите режим одним кликом:

| Команда | Режим |
|---------|-------|
| `/text` | Текстовый диалог |
| `/sts` | Голосовой STT+STS |
| `/vision` | Анализ фото + рисование по тексту |
| `/rag` | База знаний |

## Примеры

```
Привет! Расскажи о себе                    → текстовый ответ
[Голосовое в режиме /sts]                  → голосовой ответ
[Фото + «Что на картинке?»]               → анализ Vision
/vision → Нарисуй кота на кухне           → генерация изображения
/rag → Какая почта в документах?           → ответ из RAG
/stats                                    → статистика базы знаний
```

## RAG за 2 минуты

```bash
cp my_doc.pdf data/documents/
python main.py    # переиндексация при старте
```

В Telegram: `/rag` → задайте вопрос по документу.

## Документация

- [README.md](README.md) — полное руководство
- [RAG_GUIDE.md](RAG_GUIDE.md) — база знаний
- [docs/IMAGE_GENERATION.md](docs/IMAGE_GENERATION.md) — генерация изображений
- [VISUAL_GUIDE.md](VISUAL_GUIDE.md) — архитектура
- [CHANGELOG.md](CHANGELOG.md) — история изменений

## Частые проблемы

| Проблема | Решение |
|---------|---------|
| `TELEGRAM_BOT_TOKEN is not set` | Создайте `.env` из `.env.example` |
| Голос не работает | `ffmpeg -version` — установите FFmpeg |
| Картинка не генерируется | Проверьте `DALLE_MODEL=gpt-image-1` и баланс API |
| RAG пуст | Добавьте файлы в `data/documents/`, перезапустите |

Логи: `bot.log`

---

**Готово! Приятного использования.**
