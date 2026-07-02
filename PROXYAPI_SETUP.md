# Настройка ProxyAPI

ProxyAPI — доступ к OpenAI API из России без VPN.

Сайт: [proxyapi.ru](https://proxyapi.ru)

## Быстрая настройка

```env
OPENAI_API_KEY=ваш-ключ-proxyapi
USE_PROXYAPI=true
```

```bash
python main.py
```

В логах:
```
OpenAI client initialized with ProxyAPI: https://api.proxyapi.ru/openai/v1
```

## Переключение

| Режим | USE_PROXYAPI | Ключ |
|-------|--------------|------|
| ProxyAPI (Россия) | `true` | Ключ с proxyapi.ru |
| Direct OpenAI | `false` | Ключ с platform.openai.com |

## Что использует ProxyAPI

Все вызовы идут через `OPENAI_BASE_URL` в `config.py`:

- GPT-4o (текст, RAG)
- Whisper (STT)
- TTS
- GPT-4 Vision (анализ изображений)
- Images API (gpt-image-1 / DALL-E)
- Embeddings (RAG)

## Конфигурация в коде

```python
# config.py
USE_PROXYAPI = os.getenv("USE_PROXYAPI", "true").lower() == "true"
OPENAI_BASE_URL = PROXYAPI_BASE_URL if USE_PROXYAPI else "https://api.openai.com/v1"
```

```python
# services/openai_client.py
AsyncOpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
```

## Проверка

```bash
python test_bot.py
tail -f bot.log
```

## FAQ

**Нужно менять код?** Нет, только `.env`.

**Работает без VPN?** Да.

**Модель изображений?** Уточните доступные модели в личном кабинете ProxyAPI. По умолчанию в проекте: `DALLE_MODEL=gpt-image-1`.

**Вернуться на OpenAI?** `USE_PROXYAPI=false` + ключ OpenAI.

## Troubleshooting

| Ошибка | Решение |
|--------|---------|
| Invalid API Key | Ключ ProxyAPI, не OpenAI |
| Connection timeout | Проверьте интернет, статус proxyapi.ru |
| model does not exist | Смените `DALLE_MODEL` на доступную модель |
| 429 Too many requests | Подождите или проверьте лимиты |

---

См. также: [README.md](README.md) | [CHANGELOG.md](CHANGELOG.md)

*Обновлено: июль 2026*
