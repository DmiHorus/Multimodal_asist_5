# Visual Guide — архитектура Assistant Flow

Визуальное описание архитектуры и потоков данных.

## Архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                      TELEGRAM USER                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                   TELEGRAM BOT API                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              pyTelegramBotAPI (bot.py)                       │
│              infinity_polling + async handlers               │
└──────────────────────────┬──────────────────────────────────┘
                           │
     ┌─────────┬───────────┼───────────┬─────────┐
     ▼         ▼           ▼           ▼         ▼
┌────────┐ ┌──────┐ ┌─────────┐ ┌─────────┐ ┌──────┐
│ start  │ │ text │ │  voice  │ │  image  │ │ mode │
│ /help  │ │ /img │ │ /voice  │ │  photo  │ │ cmds │
│ /stats │ │      │ │         │ │  docs   │ │      │
└───┬────┘ └──┬───┘ └────┬────┘ └────┬────┘ └──┬───┘
    │         │          │           │         │
    └─────────┴──────────┴─────┬─────┴─────────┘
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    services/router.py                        │
│  route_text_request()    route_voice_request()               │
│  route_image_request()   route_image_generation_request()    │
│  route_rag_request()                                         │
└──────────────────────────┬──────────────────────────────────┘
                           │
     ┌─────────┬───────────┼───────────┬─────────┐
     ▼         ▼           ▼           ▼         ▼
┌────────┐ ┌──────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐
│  STT   │ │ TTS  │ │ Vision  │ │ Image   │ │   RAG    │
│Whisper │ │ TTS  │ │ GPT-4o  │ │ Gen API │ │ ChromaDB │
└───┬────┘ └──┬───┘ └────┬────┘ └────┬────┘ └────┬─────┘
    │         │          │           │           │
    └─────────┴──────────┴─────┬─────┴───────────┘
                               ▼
┌─────────────────────────────────────────────────────────────┐
│              OpenAI API / ProxyAPI                           │
│  GPT-4o | Whisper | TTS | Vision | gpt-image-1              │
└─────────────────────────────────────────────────────────────┘
```

## Режимы работы

```
┌─────────────────────────────────────────────────────────────┐
│                        BOT MODES                             │
├─────────────────────────────────────────────────────────────┤
│  /text   → GPT-4o диалог + авто-генерация изображений       │
│  /sts    → Voice → STT → GPT/RAG → TTS → Voice              │
│  /vision → Photo → Vision API  |  Text → Image Generation    │
│  /rag    → ChromaDB search → GPT с контекстом документов    │
└─────────────────────────────────────────────────────────────┘
```

## Поток: текстовое сообщение

```
User: "Привет!"
  → handlers/text.py → route_text_request()
  → [mode=text] OpenAI GPT-4o
  → send_plain() → User
```

## Поток: авто-RAG

```
User: "Какая почта в справке?"
  → route_text_request()
  → has_relevant_knowledge() → score < 0.40
  → query_knowledge_base() → ChromaDB → GPT-4o
  → send_plain() → User
```

## Поток: STS (голос)

```
User: [voice.ogg]
  → handlers/voice.py
  → FFmpeg: OGG → WAV
  → Whisper STT → текст
  → route_text_request()
  → [mode=sts] TTS → response.mp3
  → текст + голос → User
```

## Поток: Vision — анализ

```
User: [photo.jpg + caption]
  → handlers/image.py
  → route_image_request()
  → GPT-4o Vision → анализ
  → send_plain() → User
```

## Поток: Vision — генерация

```
User: "Нарисуй кота" (mode=vision)
  → route_text_request()
  → prepare_image_prompt() → English prompt
  → generate_image() → gpt-image-1 → PNG
  → send_photo() → User
```

## Поток: RAG

```
User: "Найди info@..." (mode=rag)
  → query_knowledge_base()
  → ChromaDB similarity search (Top-3)
  → GPT-4o + context → ответ с источниками
  → send_plain() → User
```

## RAG Pipeline

```
data/documents/*.pdf|txt|md
  → rag/loader.py (PyPDF, TextLoader)
  → Text Splitter (1000/200)
  → OpenAI Embeddings
  → ChromaDB (data/chroma_db/)
  → rag/query.py (поиск + генерация)
```

## User Session

```
UserSession (in-memory):
  user_id → {
    history: [{role, content}, ...]   # max 10 сообщений
    mode: "text" | "sts" | "vision" | "rag"
    voice: "alloy" | "echo" | ...
  }
```

## Хранение данных

```
In-Memory     → UserSession, история диалогов
data/documents/ → исходные документы RAG
data/chroma_db/ → векторный индекс ChromaDB
data/generated_images/ → временные PNG (удаляются после отправки)
bot.log       → логи приложения
```

## Lifecycle

```
STARTUP (main.py)
  → load .env (config.py)
  → import handlers (auto-register)
  → index documents → ChromaDB
  → register_bot_commands() → Telegram menu
  → infinity_polling()

RUNNING
  → receive update → handler → router → OpenAI → response

SHUTDOWN
  → close_session()
```

## Меню команд Telegram

```
/start  /help
/text   /sts   /vision   /rag      ← режимы одним кликом
/stats  /reset  /image  /voice  /voices
```

---

См. также: [README.md](README.md) | [RAG_GUIDE.md](RAG_GUIDE.md)
