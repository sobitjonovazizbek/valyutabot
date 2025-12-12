#!/bin/bash

# Bot holatini tekshirish skripti

echo "🔍 Bot holati tekshirilmoqda..."
echo ""

# Systemd service tekshirish
if systemctl is-active --quiet currency_bot 2>/dev/null; then
    echo "✅ Bot ishlayapti (systemd service)"
    echo ""
    echo "📊 Status:"
    sudo systemctl status currency_bot --no-pager -l | head -n 10
    echo ""
    echo "📝 Oxirgi loglar:"
    sudo journalctl -u currency_bot -n 20 --no-pager
else
    echo "❌ Bot ishlamayapti yoki systemd service o'rnatilmagan"
    echo ""
    echo "🔍 Process tekshirilmoqda..."
    if pgrep -f "bot.py" > /dev/null; then
        echo "✅ Bot process ishlayapti (qo'lda ishga tushirilgan)"
        ps aux | grep bot.py | grep -v grep
    else
        echo "❌ Bot process topilmadi"
        echo ""
        echo "💡 Botni ishga tushirish uchun:"
        echo "   sudo systemctl start currency_bot"
        echo "   yoki"
        echo "   ./start_bot.sh"
    fi
fi

echo ""
echo "📊 Database holati:"
if [ -f bot_database.db ]; then
    echo "✅ Database fayli mavjud"
    ls -lh bot_database.db
else
    echo "⚠️  Database fayli topilmadi (avtomatik yaratiladi)"
fi

echo ""
echo "📁 .env fayli:"
if [ -f .env ]; then
    echo "✅ .env fayli mavjud"
    if grep -q "BOT_TOKEN" .env && ! grep -q "your_bot_token" .env; then
        echo "✅ BOT_TOKEN sozlangan"
    else
        echo "❌ BOT_TOKEN to'liq sozlanmagan"
    fi
else
    echo "❌ .env fayli topilmadi!"
fi

