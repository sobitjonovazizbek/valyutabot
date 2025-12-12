# 🚀 Tezkor Start - Botni 24/7 Ishga Tushirish

## Eng Oson Usul (Systemd Service)

### 1. Serverga Kirish
```bash
ssh root@your-server-ip
```

### 2. Bot Papkasiga O'tish
```bash
cd /root/tg_botim
```

### 3. Virtual Environment Yaratish
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. .env Faylini Sozlash
```bash
nano .env
```

Quyidagilarni kiriting:
```
BOT_TOKEN=8023595184:AAEFLIFeM6-pzVlTtSOPm5oCYmrGMStcUfc
AFFILIATE_LINK=https://your-affiliate-link.com
CURRENCY_API_URL=https://cbu.uz/uz/arkhiv-kursov-valyut/json/
```

### 5. Systemd Service O'rnatish
```bash
# Service faylini ko'chirish
sudo cp currency_bot.service /etc/systemd/system/

# Service faylini tahrirlash (yo'llarni tekshiring)
sudo nano /etc/systemd/system/currency_bot.service
```

**Muhim:** `WorkingDirectory` va `ExecStart` yo'llarini o'zingizning server yo'lingizga moslashtiring!

Masalan:
```
WorkingDirectory=/root/tg_botim
ExecStart=/root/tg_botim/venv/bin/python3 /root/tg_botim/bot.py
```

### 6. Service ni Ishga Tushirish
```bash
# Systemd ni yangilash
sudo systemctl daemon-reload

# Service ni ishga tushirish
sudo systemctl start currency_bot

# Avtomatik ishga tushishini yoqish (24/7)
sudo systemctl enable currency_bot

# Statusni tekshirish
sudo systemctl status currency_bot
```

### 7. Tekshirish
```bash
# Loglarni ko'rish
sudo journalctl -u currency_bot -f

# Yoki
sudo tail -f /var/log/currency_bot.log
```

## ✅ Bot Endi 24/7 Ishlaydi!

Bot avtomatik ravishda:
- Server qayta ishga tushganda avtomatik ishga tushadi
- Xatolik bo'lsa avtomatik qayta ishga tushadi (RestartSec=10)
- Barcha loglar saqlanadi

## Botni Boshqarish

```bash
# Botni to'xtatish
sudo systemctl stop currency_bot

# Botni qayta ishga tushirish
sudo systemctl restart currency_bot

# Botni statusini ko'rish
sudo systemctl status currency_bot

# Botni avtomatik ishga tushishdan o'chirish
sudo systemctl disable currency_bot
```

## Muammo Bo'lsa?

```bash
# Xatoliklarni ko'rish
sudo journalctl -u currency_bot -n 100 --no-pager

# Yoki
sudo tail -n 100 /var/log/currency_bot_error.log
```

---

**Muvaffaqiyat! Bot endi 24/7 ishlaydi! 🎉**

