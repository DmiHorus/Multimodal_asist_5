"""
Configuration module for the Personal Assistant Telegram Bot.
Loads environment variables and provides configuration settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).parent

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("BOT_TOKEN")
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN (or BOT_TOKEN) is not set in .env file")

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set in .env file")

# ProxyAPI Configuration (для работы в России без VPN)
USE_PROXYAPI = os.getenv("USE_PROXYAPI", "true").lower() == "true"
PROXYAPI_BASE_URL = "https://api.proxyapi.ru/openai/v1"
OPENAI_BASE_URL = PROXYAPI_BASE_URL if USE_PROXYAPI else "https://api.openai.com/v1"

# Bot Modes
class BotMode:
    TEXT = "text"
    VOICE = "voice"    # alias для STS (обратная совместимость)
    STS = "sts"        # Speech-to-Speech: голос → STT → ответ → TTS → голос
    VISION = "vision"
    RAG = "rag"

# Режимы с голосовым ответом (STT + TTS)
VOICE_RESPONSE_MODES = {BotMode.VOICE, BotMode.STS}

DEFAULT_MODE = os.getenv("BOT_MODE", BotMode.TEXT)

# STS (Speech-to-Speech) settings
STS_SHOW_TRANSCRIPTION = os.getenv("STS_SHOW_TRANSCRIPTION", "true").lower() == "true"
TTS_MAX_CHARS = 4096

# Voice Configuration
class VoiceType:
    ALLOY = "alloy"      # Neutral
    ECHO = "echo"        # Male
    NOVA = "nova"        # Female
    FABLE = "fable"      # Male (British)
    ONYX = "onyx"        # Male (Deep)
    SHIMMER = "shimmer"  # Female (Warm)

DEFAULT_VOICE = os.getenv("DEFAULT_VOICE", VoiceType.ALLOY)

# OpenAI Models
GPT_MODEL = "gpt-4o"
GPT_MINI_MODEL = "gpt-4o-mini"
WHISPER_MODEL = "whisper-1"
TTS_MODEL = "tts-1"
VISION_MODEL = "gpt-4o"
DALLE_MODEL = os.getenv("DALLE_MODEL", "gpt-image-1")

# Image generation configuration
DALLE_DEFAULT_SIZE = "1024x1024"  # gpt-image-1: 1024x1024, 1024x1536, 1536x1024
DALLE_DEFAULT_QUALITY = "standard"  # dall-e-3 only: standard, hd
DALLE_DEFAULT_STYLE = "vivid"  # dall-e-3 only: vivid, natural

# Database Configuration
DB_PATH = BASE_DIR / os.getenv("DB_PATH", "data/embeddings.db")

# Data paths
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
EMBEDDINGS_DB = DATA_DIR / "embeddings.db"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
DOCUMENTS_DIR.mkdir(exist_ok=True)

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = BASE_DIR / "bot.log"

# RAG Configuration
RAG_CHUNK_SIZE = 1000
RAG_CHUNK_OVERLAP = 200
RAG_TOP_K = 3
RAG_AUTO_DETECT = os.getenv("RAG_AUTO_DETECT", "true").lower() == "true"
# Порог L2-расстояния ChromaDB: чем меньше, тем релевантнее (~0.40 — хорошее совпадение)
RAG_AUTO_SCORE_THRESHOLD = float(os.getenv("RAG_AUTO_SCORE_THRESHOLD", "0.40"))

# OpenAI Settings
TEMPERATURE = 0.7
MAX_TOKENS = 1500

# User session settings
MAX_HISTORY_LENGTH = 10  # Maximum number of messages to keep in history

