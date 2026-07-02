"""
Image Handler.
Handles image analysis with GPT-4 Vision using pyTelegramBotAPI.
Supports photos and image files sent as documents (JPEG, PNG, etc.).
"""

from pathlib import Path

from telebot import types
from bot import bot
from services.router import route_image_request
from utils.logging import logger
from utils.helpers import cleanup_file, save_file_async, send_plain, save_file_async


IMAGE_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/gif",
    "image/webp",
    "image/bmp",
    "image/tiff",
}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff", ".tif"}


def _is_image_document(document: types.Document) -> bool:
    """Check if a Telegram document is an image file."""
    if document.mime_type and document.mime_type.startswith("image/"):
        return True
    if document.file_name:
        return Path(document.file_name).suffix.lower() in IMAGE_EXTENSIONS
    return False


async def _analyze_and_reply(
    message: types.Message,
    user_id: int,
    *,
    image_url: str = None,
    image_path: Path = None,
    caption: str = None,
    source_label: str = "изображение",
) -> None:
    """Download/analyze image and send Vision API result to the user."""
    if caption:
        await send_plain(
            bot, message.chat.id,
            f"📸 Анализирую {source_label} с вопросом:\n{caption}"
        )
    else:
        await send_plain(bot, message.chat.id, f"📸 Анализирую {source_label}...")

    response = await route_image_request(
        user_id=user_id,
        image_path=image_path,
        image_url=image_url,
        caption=caption,
    )

    await send_plain(
        bot, message.chat.id,
        f"🔍 Анализ изображения:\n\n{response['text']}"
    )


@bot.message_handler(content_types=['photo'])
async def handle_photo_message(message: types.Message):
    """Handle photo messages (compressed images from Telegram gallery)."""
    user_id = message.from_user.id

    logger.info(f"Photo message from user {user_id}")

    await bot.send_chat_action(message.chat.id, 'typing')

    try:
        photo = message.photo[-1]
        caption = message.caption

        file_info = await bot.get_file(photo.file_id)
        file_url = f"https://api.telegram.org/file/bot{bot.token}/{file_info.file_path}"

        logger.debug(f"Image URL: {file_url}")

        await _analyze_and_reply(
            message, user_id,
            image_url=file_url,
            caption=caption,
            source_label="фото",
        )

    except Exception as e:
        logger.error(f"Error handling photo message: {e}", exc_info=True)
        await bot.send_message(
            message.chat.id,
            "❌ Произошла ошибка при анализе изображения.\n"
            "Попробуйте отправить другое изображение."
        )


@bot.message_handler(content_types=['document'])
async def handle_document_message(message: types.Message):
    """Handle document messages: images for Vision, PDFs for RAG hints."""
    user_id = message.from_user.id
    document = message.document

    if document.mime_type == "application/pdf":
        await bot.send_message(
            message.chat.id,
            "📄 PDF документ получен!\n\n"
            "Для добавления документов в базу знаний:\n"
            "1. Скачайте документ\n"
            "2. Поместите его в папку `data/documents/`\n"
            "3. Перезапустите бота или используйте команду индексации\n"
            "4. Переключитесь в режим RAG: /mode rag\n\n"
            "⚠️ Автоматическая загрузка документов будет добавлена в следующей версии."
        )
        return

    if not _is_image_document(document):
        await bot.send_message(
            message.chat.id,
            f"ℹ️ Получен файл: {document.file_name}\n"
            f"Тип: {document.mime_type or 'неизвестен'}\n\n"
            "Поддерживаемые типы для анализа:\n"
            "• Изображения (JPEG, PNG, GIF, WebP) — как фото или файл\n"
            "• PDF документы (для базы знаний)"
        )
        return

    # Image sent as document (e.g. Horus.jpeg)
    logger.info(
        f"Image document from user {user_id}: "
        f"{document.file_name} ({document.mime_type})"
    )

    await bot.send_chat_action(message.chat.id, 'typing')

    image_path = None
    try:
        file_info = await bot.get_file(document.file_id)
        file_bytes = await bot.download_file(file_info.file_path)

        ext = Path(document.file_name or "image.jpg").suffix.lower() or ".jpg"
        if ext not in IMAGE_EXTENSIONS:
            ext = ".jpg"
        image_path = await save_file_async(file_bytes, ext.lstrip("."))

        caption = message.caption
        logger.debug(f"Image document saved: {image_path}")

        await _analyze_and_reply(
            message, user_id,
            image_path=image_path,
            caption=caption,
            source_label=f"файл `{document.file_name}`",
        )

    except Exception as e:
        logger.error(f"Error handling image document: {e}", exc_info=True)
        await bot.send_message(
            message.chat.id,
            "❌ Произошла ошибка при анализе изображения.\n"
            "Попробуйте отправить файл ещё раз или отправьте как фото."
        )

    finally:
        cleanup_file(image_path)
