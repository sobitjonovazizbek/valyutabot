# 🚀 Serverga Deploy - 24/7 Ishga Tushirish

## Eng Tez Usul (1 daqiqa)

### Serverga Kirish va O'rnatish

```bash
# 1. Serverga kirish
ssh root@your-server-ip

# 2. Bot papkasiga o'tish (yoki yaratish)
cd /root
mkdir -p tg_botim
cd tg_botim

# 3. Fayllarni yuklash (Git, SCP yoki FTP orqali)
# Masalan, Git orqali:
git clone <your-repo> .
# yoki SCP orqali lokal mashinadan:
# scp -r * root@your-server-ip:/root/tg_botim/

# 4. O'rnatish skriptini ishga tushirish
chmod +x install.sh
./install.sh
```

**Bu skript avtomatik ravishda:**
- ✅ Python va paketlarni o'rnatadi
- ✅ Virtual environment yaratadi
- ✅ .env faylini sozlaydi
- ✅ Systemd service yaratadi
- ✅ Botni 24/7 ishga tushiradi

## Qo'lda O'rnatish

Agar skript ishlamasa, qo'lda o'rnatish:

```bash
# 1. Python va paketlar
sudo apt update
sudo apt install python3 python3-pip python3-venv -y

# 2. Bot papkasiga o'tish
cd /root/tg_botim

# 3. Virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. .env fayli
nano .env
# Quyidagilarni kiriting:
# BOT_TOKEN=8023595184:AAEFLIFeM6-pzVlTtSOPm5oCYmrGMStcUfc
# AFFILIATE_LINK=https://your-affiliate-link.com
# CURRENCY_API_URL=https://cbu.uz/uz/arkhiv-kursov-valyut/json/

# 5. Systemd service
sudo cp currency_bot.service /etc/systemd/system/
sudo nano /etc/systemd/system/currency_bot.service
# WorkingDirectory va ExecStart yo'llarini o'zgartiring

# 6. Service ni ishga tushirish
sudo systemctl daemon-reload
sudo systemctl enable currency_bot
sudo systemctl start currency_bot

# 7. Status tekshirish
sudo systemctl status currency_bot
```

## ✅ Bot Endi 24/7 Ishlaydi!

Bot avtomatik ravishda:
- 🔄 Server qayta ishga tushganda avtomatik ishga tushadi
- 🔄 Xatolik bo'lsa avtomatik qayta ishga tushadi (10 soniyada)
- 📝 Barcha loglar `/var/log/currency_bot.log` da saqlanadi

## Botni Boshqarish

```bash
# Status ko'rish
sudo systemctl status currency_bot

# Botni to'xtatish
sudo systemctl stop currency_bot

# Botni qayta ishga tushirish
sudo systemctl restart currency_bot

# Loglarni ko'rish (real-time)
sudo journalctl -u currency_bot -f

# Yoki
sudo tail -f /var/log/currency_bot.log
```

## Tekshirish

```bash
# Bot holatini tekshirish
./check_bot.sh

# Yoki
sudo systemctl status currency_bot
```

## Yangilash

```bash
# Yangi kodlarni yuklash
git pull  # yoki yangi fayllarni yuklash

# Paketlarni yangilash
source venv/bin/activate
pip install -r requirements.txt --upgrade

# Botni qayta ishga tushirish
sudo systemctl restart currency_bot
```

## Muammo Bo'lsa?

```bash
# Xatoliklarni ko'rish
sudo journalctl -u currency_bot -n 100 --no-pager

# Yoki
sudo tail -n 100 /var/log/currency_bot_error.log

# Botni qayta ishga tushirish
sudo systemctl restart currency_bot
```

## Xavfsizlik

1. ✅ `.env` faylini hech kimga ko'rsatmang
2. ✅ Server parolini kuchli qiling
3. ✅ SSH key authentication ishlatish tavsiya etiladi
4. ✅ Firewall sozlang (agar kerak bo'lsa)

---

**Muvaffaqiyat! Bot endi 24/7 ishlaydi! 🎉**

