"""
Configuration module
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Bot token from environment variable
BOT_TOKEN = os.getenv('BOT_TOKEN', '')

# Affiliate link for advertising
AFFILIATE_LINK = os.getenv('AFFILIATE_LINK', 'https://your-affiliate-link.com')

# Currency API URL (O'zbekiston Markaziy Banki API)
CURRENCY_API_URL = os.getenv('CURRENCY_API_URL', 'https://cbu.uz/uz/arkhiv-kursov-valyut/json/')

