# Генерация изображений

## Обзор

Assistant Flow генерирует изображения через OpenAI Images API. Поддерживаемые модели:

| Модель | Примечание |
|--------|------------|
| `gpt-image-1` | По умолчанию, ответ в base64 |
| `gpt-image-1-mini` | Более быстрая/дешёвая |
| `dall-e-3` | Если доступна на вашем API-ключе |

Настройка: `DALLE_MODEL=gpt-image-1` в `.env`

## Способы генерации

### 1. Режим Vision (`/vision`)

Любой текст → генерация изображения:

```
/vision
Нарисуй кота, крадущего колбасу на кухне
```

Фото в этом режиме по-прежнему **анализируются** (GPT-4 Vision).

### 2. Автоматически в текстовом режиме

Бот определяет намерение по ключевым словам:

```
Нарисуй закат над горами
Создай изображение футуристического города
Draw a robot chef in a kitchen
```

### 3. Команда `/image`

```
/image красный спортивный автомобиль на горной дороге
/image abstract painting in Picasso style
```

## Ключевые слова

Русский: нарисуй, сгенерируй изображение, создай картинку, визуализируй, покажи как выглядит

English: draw, generate image, create picture, visualize, show me what

## Технические детали

### Процесс

1. **Подготовка промпта** — GPT переводит запрос на английский и детализирует (`prepare_image_prompt`)
2. **Генерация** — OpenAI Images API (`generate_image`)
3. **Сохранение** — `data/generated_images/generated_YYYYMMDD_HHMMSS.png`
4. **Отправка** — бот отправляет изображение в чат и удаляет временный файл

### Параметры (config.py)

```python
DALLE_MODEL = "gpt-image-1"          # из .env
DALLE_DEFAULT_SIZE = "1024x1024"     # gpt-image-1: 1024x1024, 1024x1536, 1536x1024
DALLE_DEFAULT_QUALITY = "standard"   # только для dall-e-3
DALLE_DEFAULT_STYLE = "vivid"        # только для dall-e-3
```

### API-различия моделей

- **gpt-image-1**: ответ `b64_json`, без параметров `style`/`quality`
- **dall-e-3**: ответ `url`, поддерживает `style` и `quality`

Код автоматически выбирает параметры в `_build_generation_kwargs()`.

## Голосовые запросы

В режиме `/sts`:
```
[Голос] «Нарисуй кота в космосе»
→ STT → генерация → изображение в чат (без голосового ответа)
```

## Файлы

| Файл | Роль |
|------|------|
| `services/image_generation.py` | API, промпты, сохранение |
| `services/router.py` | `route_image_generation_request()`, Vision-режим |
| `handlers/text.py` | `/image`, отправка изображений |

## Troubleshooting

| Ошибка | Решение |
|--------|---------|
| `Unknown parameter: style` | Используйте `gpt-image-1` или обновите код |
| `model does not exist` | Смените `DALLE_MODEL` на доступную модель |
| Долгая генерация | Нормально: 30–60 сек для gpt-image-1 |
| `billing` / `quota` | Проверьте баланс OpenAI |
| `content_policy` | Перефразируйте запрос |

## Примеры промптов

```
Нарисуй уютную кухню с котом на подоконнике
Создай логотип для IT-компании, минимализм, синий цвет
/image steampunk airship flying over Victorian London
/vision портрет космонавта в стиле ренессанс
```

---

См. также: [README.md](../README.md) | [CHANGELOG.md](../CHANGELOG.md)
