# Serverga Deploy Qilish Ko'rsatmasi

## 1. Serverga Tizim Talablari

- Ubuntu 20.04+ yoki boshqa Linux distributivlari
- Python 3.8+ o'rnatilgan bo'lishi kerak
- Root yoki sudo huquqlari

## 2. Serverga Fayllarni Yuklash

### Variant A: Git orqali
```bash
# Git o'rnatish (agar yo'q bo'lsa)
sudo apt update
sudo apt install git -y

# Repositoryni klonlash
git clone <your-repo-url> tg_botim
cd tg_botim
```

### Variant B: SCP orqali
```bash
# Lokal mashinadan serverga yuklash
scp -r tg_botim/ root@your-server-ip:/root/
```

### Variant C: FTP/SFTP orqali
Fayllarni serverga yuklang.

## 3. Python va Paketlarni O'rnatish

```bash
# Python va pip o'rnatish
sudo apt update
sudo apt install python3 python3-pip python3-venv -y

# Bot papkasiga o'tish
cd /root/tg_botim

# Virtual environment yaratish
python3 -m venv venv

# Virtual environmentni faollashtirish
source venv/bin/activate

# Paketlarni o'rnatish
pip install --upgrade pip
pip install -r requirements.txt
```

## 4. .env Faylini Sozlash

```bash
# .env faylini yaratish
nano .env
```

`.env` fayliga quyidagilarni kiriting:
```
BOT_TOKEN=your_bot_token_here
AFFILIATE_LINK=https://your-affiliate-link.com
CURRENCY_API_URL=https://cbu.uz/uz/arkhiv-kursov-valyut/json/
```

Saqlash: `Ctrl+X`, keyin `Y`, keyin `Enter`

## 5. Botni Test Qilish

```bash
# Virtual environmentni faollashtirish
source venv/bin/activate

# Botni test qilish
python3 bot.py
```

Agar bot ishga tushsa va xatolik bo'lmasa, `Ctrl+C` bilan to'xtating.

## 6. Systemd Service Yaratish (Tavsiya etiladi)

```bash
# Service faylini ko'chirish
sudo cp currency_bot.service /etc/systemd/system/

# Service faylini tahrirlash (kerak bo'lsa)
sudo nano /etc/systemd/system/currency_bot.service

# WorkingDirectory va ExecStart yo'llarini o'zgartiring:
# WorkingDirectory=/root/tg_botim  (yoki sizning yo'lingiz)
# ExecStart=/root/tg_botim/venv/bin/python3 /root/tg_botim/bot.py

# Systemd ni yangilash
sudo systemctl daemon-reload

# Serviceni ishga tushirish
sudo systemctl start currency_bot

# Serviceni avtomatik ishga tushish uchun yoqish
sudo systemctl enable currency_bot

# Statusni tekshirish
sudo systemctl status currency_bot
```

## 7. Loglarni Ko'rish

```bash
# Bot loglari
sudo tail -f /var/log/currency_bot.log

# Xato loglari
sudo tail -f /var/log/currency_bot_error.log

# Yoki systemd loglari
sudo journalctl -u currency_bot -f
```

## 8. Botni Boshqarish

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

## 9. Screen yoki tmux orqali (Alternativ)

Agar systemd ishlatmasangiz:

```bash
# Screen o'rnatish
sudo apt install screen -y

# Screen session yaratish
screen -S currency_bot

# Virtual environmentni faollashtirish
source venv/bin/activate

# Botni ishga tushirish
python3 bot.py

# Screen dan chiqish (bot ishlashda qoladi)
# Ctrl+A, keyin D

# Screen ga qaytish
screen -r currency_bot

# Screen sessionlarni ko'rish
screen -ls
```

## 10. Firewall Sozlash (Agar kerak bo'lsa)

```bash
# UFW firewall o'rnatish
sudo apt install ufw -y

# HTTP va HTTPS portlarini ochish
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# SSH portini ochish (muhim!)
sudo ufw allow 22/tcp

# Firewallni yoqish
sudo ufw enable
```

## 11. Monitoring va Auto-restart

Bot avtomatik qayta ishga tushadi agar:
- Systemd service ishlatilsa (Restart=always)
- Screen/tmux ishlatilsa, supervisor yoki PM2 ishlatish tavsiya etiladi

## 12. Troubleshooting

### Bot ishlamayapti:
```bash
# Loglarni tekshirish
sudo journalctl -u currency_bot -n 50

# Python versiyasini tekshirish
python3 --version

# Paketlarni tekshirish
pip list | grep aiogram

# .env faylini tekshirish
cat .env
```

### Port muammosi:
Bot Telegram API dan foydalanadi, alohida port ochish kerak emas.

### Database muammosi:
```bash
# Database faylini tekshirish
ls -la bot_database.db

# Database huquqlarini tekshirish
chmod 644 bot_database.db
```

## 13. Yangilash

```bash
# Botni to'xtatish
sudo systemctl stop currency_bot

# Yangi kodlarni yuklash
git pull  # yoki yangi fayllarni yuklash

# Paketlarni yangilash
source venv/bin/activate
pip install -r requirements.txt --upgrade

# Botni qayta ishga tushirish
sudo systemctl start currency_bot
```

## 14. Xavfsizlik

1. `.env` faylini hech kimga ko'rsatmang
2. `.gitignore` da `.env` va `*.db` fayllari borligini tekshiring
3. Server parolini kuchli qiling
4. SSH key authentication ishlatish tavsiya etiladi

## 15. Backup

```bash
# Database backup
cp bot_database.db bot_database_backup_$(date +%Y%m%d).db

# Yoki avtomatik backup skripti yaratish
```

---

**Muvaffaqiyatli deploy! 🎉**

Agar muammo bo'lsa, loglarni tekshiring va xatoliklarni ko'ring.

