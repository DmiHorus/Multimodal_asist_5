"""
Helper functions for the Personal Assistant Bot.
Provides utility functions for file operations, audio conversion, etc.
"""

import os
import uuid
import shutil
import subprocess
import aiofiles
from pathlib import Path
from typing import Optional, Union

from config import BASE_DIR
from utils.logging import logger


def _find_ffmpeg() -> str:
    """Locate ffmpeg binary."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError(
            "ffmpeg не найден. Установите: brew install ffmpeg (macOS) "
            "или sudo apt-get install ffmpeg (Linux)"
        )
    return ffmpeg


def _run_ffmpeg(args: list) -> None:
    """Run ffmpeg with the given arguments."""
    cmd = [_find_ffmpeg(), *args]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        logger.error(f"ffmpeg stderr: {result.stderr}")
        raise RuntimeError(f"Ошибка конвертации аудио: {result.stderr.strip() or 'ffmpeg failed'}")


async def save_file_async(file_content: bytes, extension: str = "tmp") -> Path:
    """
    Save file content asynchronously to a temporary file.
    
    Args:
        file_content: Binary content of the file
        extension: File extension (without dot)
    
    Returns:
        Path to the saved file
    """
    filename = f"{uuid.uuid4()}.{extension}"
    filepath = BASE_DIR / "data" / filename
    
    try:
        async with aiofiles.open(filepath, 'wb') as f:
            await f.write(file_content)
        logger.debug(f"File saved: {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Error saving file: {e}")
        raise


def convert_ogg_to_wav(ogg_path: Union[str, Path]) -> Path:
    """
    Convert OGG audio file to WAV format using ffmpeg.

    Args:
        ogg_path: Path to the OGG file

    Returns:
        Path to the converted WAV file
    """
    ogg_path = Path(ogg_path)
    wav_path = ogg_path.with_suffix('.wav')

    _run_ffmpeg([
        "-i", str(ogg_path),
        "-ar", "16000",
        "-ac", "1",
        "-y",
        str(wav_path),
    ])
    logger.debug(f"Converted {ogg_path} to {wav_path}")
    return wav_path


def cleanup_file(filepath: Union[str, Path, None]) -> None:
    """
    Delete a file safely.

    Args:
        filepath: Path to the file to delete
    """
    if filepath is None:
        return
    try:
        filepath = Path(filepath)
        if filepath.exists():
            filepath.unlink()
            logger.debug(f"Cleaned up file: {filepath}")
    except Exception as e:
        logger.warning(f"Error cleaning up file {filepath}: {e}")


def cleanup_files(*filepaths: Union[str, Path]) -> None:
    """
    Delete multiple files safely.
    
    Args:
        *filepaths: Paths to files to delete
    """
    for filepath in filepaths:
        cleanup_file(filepath)


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
    
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def convert_mp3_to_ogg(mp3_path: Union[str, Path]) -> Path:
    """
    Convert MP3 audio file to OGG/Opus for Telegram voice messages.

    Args:
        mp3_path: Path to the MP3 file

    Returns:
        Path to the converted OGG file
    """
    mp3_path = Path(mp3_path)
    ogg_path = mp3_path.with_suffix('.ogg')

    _run_ffmpeg([
        "-i", str(mp3_path),
        "-c:a", "libopus",
        "-y",
        str(ogg_path),
    ])
    logger.debug(f"Converted {mp3_path} to {ogg_path}")
    return ogg_path


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to a maximum length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def is_sts_mode(mode: str) -> bool:
    """Check if the mode uses Speech-to-Speech (voice responses)."""
    from config import VOICE_RESPONSE_MODES
    return mode in VOICE_RESPONSE_MODES


async def send_plain(bot, chat_id: int, text: str, **kwargs) -> None:
    """
    Send a message without Markdown/HTML parsing.

    Use for AI-generated text that may contain _, *, ` and other special chars.
    Note: parse_mode=None falls back to bot default in pyTelegramBotAPI;
    empty string disables formatting.
    """
    await bot.send_message(chat_id, text, parse_mode="", **kwargs)


class UserSession:
    """Simple user session manager to store conversation history."""
    
    def __init__(self):
        self.sessions = {}
    
    def get_history(self, user_id: int) -> list:
        """Get conversation history for a user."""
        return self.sessions.get(user_id, [])
    
    def add_message(self, user_id: int, role: str, content: str):
        """Add a message to user's conversation history."""
        if user_id not in self.sessions:
            self.sessions[user_id] = []
        
        self.sessions[user_id].append({
            "role": role,
            "content": content
        })
        
        # Limit history length
        from config import MAX_HISTORY_LENGTH
        if len(self.sessions[user_id]) > MAX_HISTORY_LENGTH * 2:
            self.sessions[user_id] = self.sessions[user_id][-MAX_HISTORY_LENGTH * 2:]
    
    def clear_history(self, user_id: int):
        """Clear conversation history for a user."""
        if user_id in self.sessions:
            del self.sessions[user_id]
    
    def get_mode(self, user_id: int) -> str:
        """Get current mode for a user."""
        return self.sessions.get(f"{user_id}_mode", "text")
    
    def set_mode(self, user_id: int, mode: str):
        """Set mode for a user."""
        self.sessions[f"{user_id}_mode"] = mode
    
    def get_voice(self, user_id: int) -> str:
        """Get current voice setting for a user."""
        from config import DEFAULT_VOICE
        return self.sessions.get(f"{user_id}_voice", DEFAULT_VOICE)
    
    def set_voice(self, user_id: int, voice: str):
        """Set voice for a user."""
        self.sessions[f"{user_id}_voice"] = voice


# Global session manager instance
user_sessions = UserSession()

