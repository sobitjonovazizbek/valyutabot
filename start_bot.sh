#!/bin/bash

# Botni ishga tushirish skripti

cd "$(dirname "$0")"

# Virtual environmentni faollashtirish
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "❌ Virtual environment topilmadi!"
    echo "Iltimos, avval 'python3 -m venv venv' ni ishga tushiring."
    exit 1
fi

# .env faylini tekshirish
if [ ! -f .env ]; then
    echo "❌ .env fayli topilmadi!"
    echo "Iltimos, .env faylini yarating va BOT_TOKEN ni kiriting."
    exit 1
fi

# Botni ishga tushirish
echo "🚀 Bot ishga tushmoqda..."
python3 bot.py

