"""
Voice Message Handler.
Handles voice messages with STT (Speech-to-Text) and STS (Speech-to-Speech).
"""

from telebot import types
from bot import bot
from services.router import route_voice_request
from services.tts import get_available_voices, get_voice_info
from utils.logging import logger
from utils.helpers import user_sessions, save_file_async, cleanup_files, is_sts_mode, send_plain
from config import VoiceType, BotMode


@bot.message_handler(commands=['voice'])
async def cmd_voice(message: types.Message):
    """Handle /voice command - change TTS voice."""
    user_id = message.from_user.id

    args = message.text.split(maxsplit=1)

    if len(args) < 2:
        current_voice = user_sessions.get_voice(user_id)
        current_info = get_voice_info(current_voice)
        voice_list = get_available_voices()

        await bot.send_message(
            message.chat.id,
            f"🔊 **Текущий голос:** {current_info['name']} ({current_voice})\n"
            f"Тип: {current_info['type']}\n\n"
            f"{voice_list}\n"
            f"**Использование:**\n"
            f"/voice <название>\n\n"
            f"**Пример:**\n"
            f"/voice nova\n\n"
            f"💡 Голос используется в режиме STS: /mode sts"
        )
        return

    new_voice = args[1].lower()
    valid_voices = [
        VoiceType.ALLOY,
        VoiceType.ECHO,
        VoiceType.NOVA,
        VoiceType.FABLE,
        VoiceType.ONYX,
        VoiceType.SHIMMER
    ]

    if new_voice not in valid_voices:
        await bot.send_message(
            message.chat.id,
            f"❌ Неизвестный голос: `{new_voice}`\n\n"
            f"Используйте /voice для списка доступных голосов."
        )
        return

    user_sessions.set_voice(user_id, new_voice)
    logger.info(f"User {user_id} switched to voice: {new_voice}")

    voice_info = get_voice_info(new_voice)

    await bot.send_message(
        message.chat.id,
        f"✅ Голос изменен!\n\n"
        f"🔊 {voice_info['name']} ({new_voice})\n"
        f"Тип: {voice_info['type']}\n"
        f"{voice_info['description']}"
    )


@bot.message_handler(commands=['voices'])
async def cmd_voices(message: types.Message):
    """Handle /voices command - list all available voices."""
    voice_list = get_available_voices()
    await bot.send_message(message.chat.id, voice_list)


@bot.message_handler(content_types=['voice'])
async def handle_voice_message(message: types.Message):
    """
    Handle voice messages.

    В режиме STS (/mode sts):
        голос → STT → обработка → TTS → голосовой ответ
    В других режимах:
        голос → STT → текстовый ответ
    """
    user_id = message.from_user.id
    mode = user_sessions.get_mode(user_id)
    sts_mode = is_sts_mode(mode)

    logger.info(f"Voice message from user {user_id} (mode={mode}, sts={sts_mode})")

    await bot.send_chat_action(message.chat.id, 'typing')

    voice_file_path = None
    audio_response_path = None
    image_path = None

    try:
        # Скачиваем голосовое сообщение
        file_info = await bot.get_file(message.voice.file_id)
        voice_bytes = await bot.download_file(file_info.file_path)
        voice_file_path = await save_file_async(voice_bytes, "ogg")

        # STT → обработка → (TTS в режиме STS)
        response = await route_voice_request(user_id, voice_file_path)

        if response.get("error") and not response.get("transcription"):
            await send_plain(bot, message.chat.id, response["text"])
            return

        # Показываем распознанный текст
        if response.get("transcription") and response.get("show_transcription", True):
            await send_plain(
                bot, message.chat.id,
                f"🎤 Распознано (STT):\n{response['transcription']}"
            )

        # Ответ с изображением
        if response.get('has_image') and response.get('image_path'):
            await send_plain(bot, message.chat.id, response["text"])
            image_path = response['image_path']

            try:
                await bot.send_chat_action(message.chat.id, 'upload_photo')
                with open(image_path, 'rb') as photo:
                    caption = response.get('revised_prompt', '')
                    if len(caption) > 1024:
                        caption = caption[:1021] + "..."
                    await bot.send_photo(
                        message.chat.id,
                        photo,
                        caption=caption if caption else None
                    )
                logger.info(f"Image sent to user {user_id} (from voice message)")
            except Exception as img_error:
                logger.error(f"Error sending image: {img_error}")
            return

        audio_response_path = response.get("voice_path")

        if sts_mode and audio_response_path:
            # STS: отправляем голосовой ответ
            await bot.send_chat_action(message.chat.id, 'record_voice')
            with open(audio_response_path, 'rb') as audio:
                await bot.send_voice(message.chat.id, audio)
            logger.info(f"STS voice response sent to user {user_id}")

            # Дублируем текстом (удобно для копирования)
            await send_plain(bot, message.chat.id, response["text"])
        else:
            # Не STS: только текстовый ответ после STT
            await send_plain(bot, message.chat.id, response["text"])
            if not sts_mode:
                await bot.send_message(
                    message.chat.id,
                    "💡 Для голосовых ответов переключитесь: /mode sts"
                )

    except Exception as e:
        logger.error(f"Error handling voice message: {e}", exc_info=True)
        await bot.send_message(
            message.chat.id,
            "❌ Произошла ошибка при обработке голосового сообщения.\n"
            "Попробуйте еще раз."
        )

    finally:
        cleanup_files(voice_file_path, audio_response_path, image_path)


@bot.message_handler(content_types=['audio'])
async def handle_audio_message(message: types.Message):
    """Handle audio files (similar to voice)."""
    await bot.send_message(
        message.chat.id,
        "ℹ️ Для обработки аудио используйте голосовые сообщения.\n"
        "Аудиофайлы в виде документов не поддерживаются."
    )
