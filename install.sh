#!/bin/bash

# To'liq o'rnatish skripti

set -e

echo "🚀 Tezkor Valyuta Bot - To'liq O'rnatish"
echo "=========================================="
echo ""

# 1. Python tekshirish
echo "1️⃣  Python versiyasi tekshirilmoqda..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 topilmadi! O'rnatilmoqda..."
    sudo apt update
    sudo apt install python3 python3-pip python3-venv -y
else
    echo "✅ Python3 topildi: $(python3 --version)"
fi

# 2. Virtual environment
echo ""
echo "2️⃣  Virtual environment yaratilmoqda..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment yaratildi"
else
    echo "✅ Virtual environment mavjud"
fi

# 3. Paketlarni o'rnatish
echo ""
echo "3️⃣  Paketlar o'rnatilmoqda..."
source venv/bin/activate
pip install --upgrade pip --quiet
pip install -r requirements.txt
echo "✅ Paketlar o'rnatildi"

# 4. .env faylini tekshirish
echo ""
echo "4️⃣  .env fayli tekshirilmoqda..."
if [ ! -f .env ]; then
    echo "⚠️  .env fayli topilmadi!"
    echo "📝 .env fayli yaratilmoqda..."
    cat > .env << EOF
BOT_TOKEN=8023595184:AAEFLIFeM6-pzVlTtSOPm5oCYmrGMStcUfc
AFFILIATE_LINK=https://your-affiliate-link.com
CURRENCY_API_URL=https://cbu.uz/uz/arkhiv-kursov-valyut/json/
EOF
    echo "✅ .env fayli yaratildi"
    echo "⚠️  Iltimos, .env faylini tahrirlang va BOT_TOKEN ni tekshiring!"
else
    echo "✅ .env fayli mavjud"
fi

# 5. Database tekshirish
echo ""
echo "5️⃣  Database tekshirilmoqda..."
if [ ! -f bot_database.db ]; then
    echo "ℹ️  Database avtomatik yaratiladi (birinchi ishga tushganda)"
else
    echo "✅ Database mavjud"
fi

# 6. Systemd service
echo ""
echo "6️⃣  Systemd service sozlanmoqda..."
CURRENT_DIR=$(pwd)
SERVICE_FILE="/etc/systemd/system/currency_bot.service"

# Service faylini yaratish
sudo tee $SERVICE_FILE > /dev/null << EOF
[Unit]
Description=Tezkor Valyuta Konvertori va Ogohlantirish Boti
After=network.target
Wants=network-online.target

[Service]
Type=simple
User=root
WorkingDirectory=$CURRENT_DIR
Environment="PATH=$CURRENT_DIR/venv/bin"
ExecStart=$CURRENT_DIR/venv/bin/python3 $CURRENT_DIR/bot.py
Restart=always
RestartSec=10
StartLimitInterval=200
StartLimitBurst=5

# Logging
StandardOutput=append:/var/log/currency_bot.log
StandardError=append:/var/log/currency_bot_error.log
SyslogIdentifier=currency_bot

# Security
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF

echo "✅ Service fayli yaratildi: $SERVICE_FILE"

# 7. Service ni ishga tushirish
echo ""
echo "7️⃣  Service ishga tushirilmoqda..."
sudo systemctl daemon-reload
sudo systemctl enable currency_bot
sudo systemctl start currency_bot

# 8. Status tekshirish
echo ""
echo "8️⃣  Bot statusi tekshirilmoqda..."
sleep 2
if sudo systemctl is-active --quiet currency_bot; then
    echo "✅ Bot muvaffaqiyatli ishga tushdi!"
    echo ""
    echo "📊 Status:"
    sudo systemctl status currency_bot --no-pager -l | head -n 15
else
    echo "❌ Bot ishga tushmadi!"
    echo "📝 Xatoliklarni ko'rish:"
    sudo journalctl -u currency_bot -n 20 --no-pager
fi

echo ""
echo "=========================================="
echo "✅ O'rnatish yakunlandi!"
echo ""
echo "📋 Foydali buyruqlar:"
echo "   sudo systemctl status currency_bot  - Status ko'rish"
echo "   sudo systemctl restart currency_bot  - Qayta ishga tushirish"
echo "   sudo journalctl -u currency_bot -f   - Loglarni ko'rish"
echo "   ./check_bot.sh                       - Bot holatini tekshirish"
echo ""
echo "🎉 Bot endi 24/7 ishlaydi!"

