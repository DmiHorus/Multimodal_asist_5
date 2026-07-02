# Assistant Flow — мультимодальный Telegram-бот

Telegram-бот «Assistant Flow» — личный мультимодальный ассистент на Python с поддержкой текста, голоса (STT/TTS), анализа и генерации изображений, а также базы знаний (RAG).

## Возможности

| Режим | Команда | Что умеет |
|-------|---------|-----------|
| **Text** | `/text` | Диалог с GPT-4o, автоопределение запросов на генерацию изображений |
| **STS** | `/sts` | Голос → Whisper STT → ответ → TTS → голосовой ответ |
| **Vision** | `/vision` | Анализ фото/файлов + генерация картинок по текстовому описанию |
| **RAG** | `/rag` | Ответы по документам из `data/documents/` (ChromaDB + LangChain) |

Дополнительно:
- Авто-RAG в текстовом режиме (`RAG_AUTO_DETECT=true`)
- Меню команд Telegram — переключение режимов одним кликом
- Поддержка JPEG/PNG как фото и как документ (файл)
- ProxyAPI или прямой OpenAI API

## Быстрый старт

### 1. Требования

- Python 3.10+ (протестировано на 3.14)
- [FFmpeg](https://ffmpeg.org/) — для конвертации голосовых сообщений
- Telegram Bot Token ([@BotFather](https://t.me/BotFather))
- OpenAI API Key ([platform.openai.com](https://platform.openai.com)) или [ProxyAPI](https://proxyapi.ru)

### 2. Установка

```bash
git clone <repository-url>
cd Multimodal_asist_5

python3 -m venv venv
source venv/bin/activate          # Linux/macOS
# venv\Scripts\activate           # Windows

pip install -r requirements.txt

# FFmpeg
brew install ffmpeg               # macOS
sudo apt-get install ffmpeg       # Ubuntu/Debian
```

### 3. Настройка `.env`

Скопируйте `.env.example` в `.env` и заполните:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
OPENAI_API_KEY=sk-your-openai-key
USE_PROXYAPI=false
BOT_MODE=text
DEFAULT_VOICE=alloy
DALLE_MODEL=gpt-image-1
RAG_AUTO_DETECT=true
LOG_LEVEL=INFO
```

### 4. Запуск

```bash
python main.py
```

В Telegram: `/start` → выберите режим из меню (кнопка `/` в поле ввода).

## Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Приветствие и инициализация сессии |
| `/help` | Полная справка |
| `/text` | Текстовый режим (GPT) |
| `/sts` | Голосовой режим STT+STS |
| `/vision` | Анализ фото и генерация по тексту |
| `/rag` | База знаний |
| `/stats` | Статистика RAG-индекса |
| `/reset` | Очистить историю диалога |
| `/image <описание>` | Сгенерировать изображение |
| `/voice <имя>` | Выбрать голос TTS |
| `/voices` | Список голосов |
| `/mode <режим>` | Переключение режима (legacy) |

## Примеры использования

**Текст:**
```
Объясни квантовую запутанность простыми словами
```

**STS (режим `/sts`):**
```
[Голосовое] «Расскажи интересный факт про космос»
→ текст транскрипции + текстовый ответ + голосовой ответ
```

**Vision — анализ:**
```
/vision
[Отправить фото с подписью «Что на изображении?»]
```

**Vision — генерация:**
```
/vision
Нарисуй кота, крадущего колбасу на кухне
```

**RAG:**
```
/rag
Какая почта указана в документах?
```

**Генерация изображений (из любого режима):**
```
Нарисуй закат над горами
/image футуристический город в стиле cyberpunk
```

## RAG — база знаний

1. Положите файлы `.pdf`, `.txt`, `.md` в `data/documents/`
2. Перезапустите бота — документы проиндексируются автоматически
3. Используйте `/rag` или задавайте вопрос в текстовом режиме (если включён `RAG_AUTO_DETECT`)

Проверка: `/stats`

**Чистая переиндексация** (при дубликатах фрагментов):
```bash
rm -rf data/chroma_db
python main.py
```

Подробнее: [RAG_GUIDE.md](RAG_GUIDE.md)

## Генерация изображений

- Модель по умолчанию: `gpt-image-1` (настраивается через `DALLE_MODEL`)
- Альтернатива: `dall-e-3` (если доступна на вашем API-ключе)
- В режиме `/vision` любой текст → генерация изображения
- В текстовом режиме — автоопределение по ключевым словам («нарисуй», «создай картинку»…)

Подробнее: [docs/IMAGE_GENERATION.md](docs/IMAGE_GENERATION.md)

## ProxyAPI (Россия без VPN)

```env
USE_PROXYAPI=true
OPENAI_API_KEY=ваш-ключ-proxyapi
```

Подробнее: [PROXYAPI_SETUP.md](PROXYAPI_SETUP.md)

## Структура проекта

```
Multimodal_asist_5/
├── main.py                 # Точка входа, индексация RAG, регистрация команд
├── bot.py                  # Экземпляр pyTelegramBotAPI
├── config.py               # Конфигурация и переменные окружения
├── requirements.txt
│
├── handlers/               # Обработчики Telegram
│   ├── start.py            # /start, /help, /reset, /stats
│   ├── text.py             # Текст, /mode, /text, /sts, /vision, /rag, /image
│   ├── voice.py            # Голос, /voice, /voices
│   ├── image.py            # Фото и документы (Vision)
│   └── document_upload.py  # Загрузка документов (опционально)
│
├── services/
│   ├── openai_client.py    # GPT, Whisper, TTS, Vision
│   ├── router.py           # Маршрутизация запросов
│   ├── stt.py              # Speech-to-Text
│   ├── tts.py              # Text-to-Speech
│   ├── vision.py           # Анализ изображений
│   └── image_generation.py # Генерация изображений
│
├── rag/
│   ├── loader.py           # Загрузка PDF/TXT/MD
│   ├── index.py            # ChromaDB индекс
│   └── query.py            # Поиск и ответы RAG
│
├── utils/
│   ├── bot_commands.py     # Меню команд Telegram
│   ├── helpers.py          # Сессии, ffmpeg, send_plain
│   └── logging.py
│
├── data/
│   ├── documents/          # Исходные документы RAG
│   ├── chroma_db/          # Векторная БД (создаётся автоматически)
│   └── generated_images/   # Сгенерированные изображения
│
├── tests/                  # pytest-тесты
└── docs/                   # Дополнительная документация
```

## Конфигурация

Основные переменные окружения:

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `TELEGRAM_BOT_TOKEN` | — | Токен Telegram-бота |
| `OPENAI_API_KEY` | — | Ключ OpenAI или ProxyAPI |
| `USE_PROXYAPI` | `true` | Использовать ProxyAPI |
| `BOT_MODE` | `text` | Режим по умолчанию |
| `DEFAULT_VOICE` | `alloy` | Голос TTS |
| `DALLE_MODEL` | `gpt-image-1` | Модель генерации изображений |
| `RAG_AUTO_DETECT` | `true` | Авто-RAG в текстовом режиме |
| `RAG_AUTO_SCORE_THRESHOLD` | `0.40` | Порог релевантности для авто-RAG |
| `STS_SHOW_TRANSCRIPTION` | `true` | Показывать транскрипцию в STS |
| `LOG_LEVEL` | `INFO` | Уровень логирования |

## Тестирование

```bash
pytest
pytest -v
pytest tests/test_rag.py
```

Логи: `bot.log`

## Устранение неполадок

| Проблема | Решение |
|---------|---------|
| Бот не запускается | Проверьте `.env`, токены, `pip install -r requirements.txt` |
| Голос не распознаётся | Установите FFmpeg: `ffmpeg -version` |
| Ошибка генерации изображений | Проверьте `DALLE_MODEL` (попробуйте `gpt-image-1`) и баланс API |
| RAG не находит ответы | `/stats`, добавьте документы, `rm -rf data/chroma_db` + перезапуск |
| Ошибки Markdown в ответах | Исправлено через `send_plain()` — перезапустите бота |

## Документация

| Файл | Содержание |
|------|------------|
| [START_HERE.md](START_HERE.md) | Быстрый старт за 5 минут |
| [RAG_GUIDE.md](RAG_GUIDE.md) | Работа с базой знаний |
| [docs/IMAGE_GENERATION.md](docs/IMAGE_GENERATION.md) | Генерация изображений |
| [VISUAL_GUIDE.md](VISUAL_GUIDE.md) | Архитектура и потоки данных |
| [PROXYAPI_SETUP.md](PROXYAPI_SETUP.md) | Настройка ProxyAPI |
| [CHANGELOG.md](CHANGELOG.md) | История изменений |
| [lesson.md](lesson.md) | Материалы учебного курса |

## Технологии

- **Python 3.10+**, asyncio
- **pyTelegramBotAPI** — Telegram Bot API
- **OpenAI API** — GPT-4o, Whisper, TTS, Vision, gpt-image-1
- **LangChain + ChromaDB** — RAG
- **FFmpeg** — конвертация аудио (OGG → WAV)
- **pytest** — тестирование

## Лицензия

MIT License
