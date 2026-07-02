# Changelog

## [1.2.0] — 2026-07-02

### Добавлено
- Режим `/vision`: генерация изображений по тексту (не только анализ фото)
- Отдельные команды режимов в меню Telegram: `/text`, `/sts`, `/vision`, `/rag`
- Поддержка модели `gpt-image-1` для генерации изображений (base64-ответ)
- Авто-RAG в текстовом режиме (`RAG_AUTO_DETECT`)
- Режим STS (Speech-to-Speech): голос → STT → ответ → TTS → голос
- Анализ JPEG/PNG, отправленных как документ (файл)
- Расширенная команда `/stats` (список файлов, фрагменты)
- `prepare_image_prompt()` — подготовка промпта на английском
- `.env.example` с полным списком переменных

### Исправлено
- DALL-E API: ошибка `Unknown parameter: style` — параметры зависят от модели
- Конвертация голоса через FFmpeg вместо pydub (Python 3.14)
- Markdown-ошибки в ответах GPT (`send_plain()` с `parse_mode=""`)
- Fallback `BOT_TOKEN` → `TELEGRAM_BOT_TOKEN` в config
- LangChain import: `langchain_core.documents`
- RAG: улучшен system prompt, `has_relevant_knowledge()`

### Изменено
- `DALLE_MODEL` по умолчанию: `gpt-image-1` (вместо `dall-e-3`)
- Меню команд: 11 команд без дублей
- Обновлена вся документация проекта

---

## [1.1.0] — 2024-12-09

### Добавлено
- Автоматическая генерация изображений (DALL-E / OpenAI Images API)
- Команда `/image`
- `services/image_generation.py`
- ProxyAPI поддержка (`USE_PROXYAPI`)
- Документация по генерации изображений

---

## [1.0.0] — 2024-12-09

### Добавлено
- Telegram-бот на pyTelegramBotAPI
- Текстовый режим (GPT-4o)
- Голосовые сообщения (Whisper STT + TTS)
- Анализ изображений (GPT-4 Vision)
- RAG с ChromaDB + LangChain
- Команды: `/start`, `/help`, `/mode`, `/voice`, `/reset`, `/stats`
