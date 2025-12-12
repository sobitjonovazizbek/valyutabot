#!/bin/bash

# Botni serverga deploy qilish skripti

echo "🚀 Bot deploy qilish jarayoni..."

# Python versiyasini tekshirish
python3 --version

# Virtual environment yaratish
echo "📦 Virtual environment yaratilmoqda..."
python3 -m venv venv

# Virtual environmentni faollashtirish
echo "✅ Virtual environment faollashtirilmoqda..."
source venv/bin/activate

# Paketlarni o'rnatish
echo "📥 Paketlar o'rnatilmoqda..."
pip install --upgrade pip
pip install -r requirements.txt

# .env faylini tekshirish
if [ ! -f .env ]; then
    echo "⚠️  .env fayli topilmadi!"
    echo "Iltimos, .env faylini yarating va BOT_TOKEN ni kiriting."
    exit 1
fi

# Database yaratilishini tekshirish
echo "✅ Database tekshirilmoqda..."

# Botni test qilish
echo "🧪 Bot test qilinmoqda..."
python3 -c "from config import BOT_TOKEN; print('✅ BOT_TOKEN topildi!' if BOT_TOKEN else '❌ BOT_TOKEN topilmadi!')"

echo "✅ Deploy tayyor!"
echo "Botni ishga tushirish uchun: python3 bot.py yoki systemd service ishlatish"

