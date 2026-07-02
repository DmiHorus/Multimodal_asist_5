# Резюме изменений

> Актуальная история: **[CHANGELOG.md](CHANGELOG.md)**

## Текущая версия: 1.2.0 (2026-07-02)

### Основные возможности
- Мультимодальный Telegram-бот (pyTelegramBotAPI)
- Режимы: `/text`, `/sts`, `/vision`, `/rag` — одним кликом из меню
- Vision: анализ фото + генерация по тексту
- STS: голос → STT → ответ → TTS → голос
- RAG: ChromaDB + LangChain + авто-RAG
- Генерация изображений: gpt-image-1
- ProxyAPI или прямой OpenAI

### Ключевые файлы
| Модуль | Файлы |
|--------|-------|
| Handlers | `handlers/start.py`, `text.py`, `voice.py`, `image.py` |
| Services | `services/router.py`, `image_generation.py`, `openai_client.py` |
| RAG | `rag/index.py`, `query.py`, `loader.py` |
| Config | `config.py`, `.env`, `.env.example` |
| Docs | `README.md`, `docs/` |

### Документация
Вся документация обновлена — начните с [README.md](README.md) или [START_HERE.md](START_HERE.md).
