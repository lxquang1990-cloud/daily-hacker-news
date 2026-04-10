#!/usr/bin/env python3
"""
Cấu hình cho Daily Hacker News Automation
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Facebook Configuration
FACEBOOK_PAGE_ID = os.getenv("FACEBOOK_PAGE_ID", "")
FACEBOOK_USER_TOKEN = os.getenv("FACEBOOK_USER_TOKEN", "")
FACEBOOK_APP_ID = os.getenv("FACEBOOK_APP_ID", "")
FACEBOOK_APP_SECRET = os.getenv("FACEBOOK_APP_SECRET", "")

# Translation Configuration
TRANSLATION_SERVICE = os.getenv("TRANSLATION_SERVICE", "google_free")  # google_free | libretranslate
LIBRETRANSLATE_URL = os.getenv("LIBRETRANSLATE_URL", "https://libretranslate.de")  # Public instance
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")  # Backup if needed

# RSS Configuration
RSS_FEED_URL = "https://feeds.feedburner.com/TheHackersNews"
ARTICLES_PER_RUN = 10

# Timing
POST_DELAY_SECONDS = 2
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 2

# Database
DATABASE_PATH = os.getenv("DATABASE_PATH", "data/posts.db")

# Logging
LOG_DIR = os.getenv("LOG_DIR", "logs")

# Hashtags
HASHTAGS = "#HackerNews #BảoMật #CNTT #TheHackerNews #CyberSecurity"