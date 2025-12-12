#!/bin/bash

# Botni yangilash skripti

echo "🔄 Bot yangilanmoqda..."

# Botni to'xtatish (agar systemd ishlatilsa)
if systemctl is-active --quiet currency_bot; then
    echo "⏸️  Bot to'xtatilmoqda..."
    sudo systemctl stop currency_bot
fi

# Virtual environmentni faollashtirish
cd "$(dirname "$0")"
source venv/bin/activate

# Paketlarni yangilash
echo "📦 Paketlar yangilanmoqda..."
pip install --upgrade pip
pip install -r requirements.txt --upgrade

# Database backup
if [ -f bot_database.db ]; then
    echo "💾 Database backup qilinmoqda..."
    cp bot_database.db "bot_database_backup_$(date +%Y%m%d_%H%M%S).db"
fi

# Botni qayta ishga tushirish
if systemctl is-enabled --quiet currency_bot; then
    echo "▶️  Bot qayta ishga tushirilmoqda..."
    sudo systemctl start currency_bot
    sudo systemctl status currency_bot
else
    echo "✅ Yangilash yakunlandi!"
    echo "Botni qo'lda ishga tushirish uchun: ./start_bot.sh"
fi

