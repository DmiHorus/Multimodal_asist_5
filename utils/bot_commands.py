"""
Telegram bot command menu registration.
Commands appear in the input field when the user types '/'.
"""

from telebot.types import BotCommand

from utils.logging import logger


BOT_COMMANDS = [
    BotCommand("start", "Начать работу с ботом"),
    BotCommand("help", "Справка по всем возможностям"),
    # Режимы — переключение одним кликом
    BotCommand("text", "📝 Текстовый режим (GPT)"),
    BotCommand("sts", "🎤 Голосовой режим STT+STS"),
    BotCommand("vision", "📸 Анализ фото и генерация"),
    BotCommand("rag", "📚 База знаний (RAG)"),
    # Прочие команды
    BotCommand("stats", "Статистика базы знаний"),
    BotCommand("reset", "Очистить историю диалога"),
    BotCommand("image", "Сгенерировать изображение"),
    BotCommand("voice", "Выбрать голос для ответов"),
    BotCommand("voices", "Список доступных голосов"),
]


async def register_bot_commands(bot) -> None:
    """Register command menu in Telegram (single list, no duplicates)."""
    try:
        await bot.delete_my_commands()
        await bot.delete_my_commands(language_code="ru")
        await bot.set_my_commands(BOT_COMMANDS)
        logger.info(f"Registered {len(BOT_COMMANDS)} bot commands in Telegram menu")
    except Exception as e:
        logger.error(f"Failed to register bot commands: {e}", exc_info=True)
        raise
