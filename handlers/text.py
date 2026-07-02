"""
Text Message Handler.
Handles regular text messages from users using pyTelegramBotAPI.
"""

from telebot import types
from bot import bot
from services.router import route_text_request
from utils.logging import logger
from utils.helpers import user_sessions, is_sts_mode, send_plain
from config import BotMode


MODE_DESCRIPTIONS = {
    BotMode.TEXT: "📝 Текстовый режим — обычный диалог с GPT-4o",
    BotMode.STS: "🎤 Режим STS — голосовые сообщения → голосовые ответы (STT + TTS)",
    BotMode.VOICE: "🎤 Режим STS — голосовые сообщения → голосовые ответы (STT + TTS)",
    BotMode.VISION: "📸 Режим Vision — отправляйте фото для анализа или текст для генерации изображения",
    BotMode.RAG: "📚 Режим RAG — ответы из базы знаний",
}


async def _apply_mode(message: types.Message, new_mode: str) -> None:
    """Switch user mode and confirm."""
    user_id = message.from_user.id
    if new_mode == BotMode.VOICE:
        new_mode = BotMode.STS

    user_sessions.set_mode(user_id, new_mode)
    logger.info(f"User {user_id} switched to mode: {new_mode}")
    await send_plain(
        bot, message.chat.id,
        f"✅ Режим изменён!\n\n{MODE_DESCRIPTIONS[new_mode]}"
    )


@bot.message_handler(commands=['text'])
async def cmd_mode_text(message: types.Message):
    """Switch to text mode."""
    await _apply_mode(message, BotMode.TEXT)


@bot.message_handler(commands=['sts'])
async def cmd_mode_sts(message: types.Message):
    """Switch to STS (Speech-to-Speech) mode."""
    await _apply_mode(message, BotMode.STS)


@bot.message_handler(commands=['vision'])
async def cmd_mode_vision(message: types.Message):
    """Switch to vision mode."""
    await _apply_mode(message, BotMode.VISION)


@bot.message_handler(commands=['rag'])
async def cmd_mode_rag(message: types.Message):
    """Switch to RAG mode."""
    await _apply_mode(message, BotMode.RAG)


@bot.message_handler(commands=['mode'])
async def cmd_mode(message: types.Message):
    """Handle /mode command - change bot mode (legacy, with argument)."""
    user_id = message.from_user.id

    args = message.text.split(maxsplit=1)

    if len(args) < 2:
        current_mode = user_sessions.get_mode(user_id)

        mode_info = (
            f"🔧 Текущий режим: {current_mode}\n\n"
            "Переключение одним кликом из меню:\n"
            "/text — текстовый режим\n"
            "/sts — голосовой STT+STS\n"
            "/vision — анализ фото и генерация по тексту\n"
            "/rag — база знаний\n\n"
            "Или: /mode <название> (например /mode rag)"
        )

        await send_plain(bot, message.chat.id, mode_info)
        return

    new_mode = args[1].lower()
    valid_modes = [BotMode.TEXT, BotMode.STS, BotMode.VOICE, BotMode.VISION, BotMode.RAG]

    if new_mode not in valid_modes:
        await send_plain(
            bot, message.chat.id,
            f"❌ Неизвестный режим: {new_mode}\n\n"
            "Доступные режимы: text, sts, vision, rag"
        )
        return

    await _apply_mode(message, new_mode)


@bot.message_handler(commands=['image'])
async def cmd_image(message: types.Message):
    """Handle /image command - generate image with specific parameters."""
    user_id = message.from_user.id
    
    # Parse command arguments
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        help_text = """🎨 **Генерация изображений**

**Автоматическая генерация:**
Просто напишите "Нарисуй...", "Создай изображение..." и ИИ автоматически создаст картинку.

**Примеры:**
• Нарисуй кота в космосе
• Создай изображение футуристического города
• Сгенерируй картинку заката на море

**Прямая команда:**
/image <описание>

Бот использует DALL-E 3 для создания изображений высокого качества."""
        
        await bot.send_message(message.chat.id, help_text)
        return
    
    prompt = args[1]
    
    logger.info(f"Direct image generation request from user {user_id}")
    
    # Show typing indicator
    await bot.send_chat_action(message.chat.id, 'typing')
    
    try:
        # Generate image directly
        from services.router import route_image_generation_request
        from utils.helpers import cleanup_file
        
        response = await route_image_generation_request(
            user_id=user_id,
            prompt=prompt,
            original_text=prompt
        )
        
        # Send text response
        await send_plain(bot, message.chat.id, response["text"])
        
        # Send image if generated successfully
        if response.get('has_image') and response.get('image_path'):
            await bot.send_chat_action(message.chat.id, 'upload_photo')
            
            image_path = response['image_path']
            try:
                with open(image_path, 'rb') as photo:
                    caption = response.get('revised_prompt', '')
                    if len(caption) > 1024:
                        caption = caption[:1021] + "..."
                    
                    await bot.send_photo(
                        message.chat.id,
                        photo,
                        caption=caption if caption else None
                    )
            finally:
                cleanup_file(image_path)
    
    except Exception as e:
        logger.error(f"Error in /image command: {e}", exc_info=True)
        await bot.send_message(
            message.chat.id,
            "❌ Произошла ошибка при генерации изображения.\n"
            "Попробуйте еще раз или перефразируйте запрос."
        )


@bot.message_handler(func=lambda message: message.content_type == 'text' and not message.text.startswith('/'))
async def handle_text_message(message: types.Message):
    """Handle regular text messages."""
    user_id = message.from_user.id
    text = message.text
    
    logger.info(f"Text message from user {user_id}: {text[:50]}...")

    mode = user_sessions.get_mode(user_id)
    chat_action = 'upload_photo' if mode == BotMode.VISION else 'typing'
    await bot.send_chat_action(message.chat.id, chat_action)
    
    try:
        # Route request
        response = await route_text_request(user_id, text)
        
        # Check if response contains an image
        if response.get('has_image') and response.get('image_path'):
            # Send text response first
            await send_plain(bot, message.chat.id, response["text"])
            
            # Then send the generated image
            from utils.helpers import cleanup_file
            image_path = response['image_path']
            
            try:
                # Show uploading photo action
                await bot.send_chat_action(message.chat.id, 'upload_photo')
                
                # Send image
                with open(image_path, 'rb') as photo:
                    caption = response.get('revised_prompt', '')
                    if len(caption) > 1024:
                        caption = caption[:1021] + "..."
                    
                    await bot.send_photo(
                        message.chat.id, 
                        photo,
                        caption=caption if caption else None
                    )
                
                logger.info(f"Image sent to user {user_id}")
                
            finally:
                # Cleanup generated image file
                cleanup_file(image_path)
            
            return
        
        # В режиме STS текстовые сообщения тоже отвечают голосом
        if is_sts_mode(user_sessions.get_mode(user_id)):
            # Generate voice response
            from services.tts import generate_voice_response
            from utils.helpers import cleanup_file
            
            voice_path = await generate_voice_response(
                response["text"],
                voice=user_sessions.get_voice(user_id)
            )
            
            try:
                # Send text first
                await send_plain(bot, message.chat.id, response["text"])
                
                # Then send voice
                with open(voice_path, 'rb') as audio:
                    await bot.send_voice(message.chat.id, audio)
                
            finally:
                # Cleanup
                cleanup_file(voice_path)
        else:
            # Send text response
            await send_plain(bot, message.chat.id, response["text"])
    
    except Exception as e:
        logger.error(f"Error handling text message: {e}", exc_info=True)
        await bot.send_message(
            message.chat.id,
            "❌ Произошла ошибка при обработке сообщения.\n"
            "Попробуйте еще раз или используйте /reset для сброса."
        )
