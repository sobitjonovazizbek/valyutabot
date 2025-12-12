# 💱 Tezkor Valyuta Konvertori va Ogohlantirish Boti

Fast Currency Converter and Alert Bot for Uzbekistan

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![aiogram](https://img.shields.io/badge/aiogram-3.23+-green.svg)](https://docs.aiogram.dev/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📋 Tarkib

- [Xususiyatlar](#-xususiyatlar)
- [O'rnatish](#-ornatish)
- [Ishga Tushirish](#-ishga-tushirish)
- [Foydalanish](#-foydalanish)
- [Serverga Deploy](#-serverga-deploy)
- [Loyiha Strukturasi](#-loyiha-strukturasi)
- [Texnik Ma'lumotlar](#-texnik-malumotlar)

## ✨ Xususiyatlar

- 💱 **Tezkor Konvertatsiya**: UZS, USD, EUR, RUB, KZT o'rtasida tezkor konvertatsiya
- 🔔 **Kurs Ogohlantirishlari**: Kurs belgilangan chegaraga yetganda avtomatik ogohlantirish
- 📊 **Kunlik Hisobotlar**: Har kuni soat 10:00 da valyuta kurslari hisoboti
- ⭐ **Sevimli Juftliklar**: Tez kirish uchun sevimli valyuta juftliklarini saqlash
- 📜 **Konvertatsiya Tarixi**: Oxirgi konvertatsiyalarni ko'rish
- 📈 **Statistika**: Foydalanuvchi statistikasi va faollik
- 🎯 **Qulay Interfeys**: Reply keyboard va inline buttonlar
- 🌍 **O'zbek Tili**: Barcha matnlar o'zbek tilida

## 🚀 O'rnatish

### Talablar

- Python 3.8+
- pip
- Telegram Bot Token ([@BotFather](https://t.me/BotFather) dan olish)

### Qadamlar

1. **Repository ni klonlash:**
```bash
git clone https://github.com/YOUR_USERNAME/currency-bot.git
cd currency-bot
```

2. **Virtual environment yaratish:**
```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. **Paketlarni o'rnatish:**
```bash
pip install -r requirements.txt
```

4. **.env faylini yaratish:**
```bash
cp .env.example .env
nano .env  # yoki boshqa editor
```

`.env` fayliga quyidagilarni kiriting:
```
BOT_TOKEN=your_bot_token_here
AFFILIATE_LINK=https://your-affiliate-link.com
CURRENCY_API_URL=https://cbu.uz/uz/arkhiv-kursov-valyut/json/
```

5. **Botni ishga tushirish:**
```bash
python bot.py
```

## 💻 Ishga Tushirish

### Lokal (Development)

```bash
python bot.py
```

### Server (Production)

Batafsil ko'rsatma: [DEPLOY.md](DEPLOY.md) yoki [QUICK_START.md](QUICK_START.md)

```bash
# Avtomatik o'rnatish
chmod +x install.sh
./install.sh

# Yoki qo'lda
sudo systemctl start currency_bot
```

## 📖 Foydalanish

### Asosiy Buyruqlar

- `/start` - Botni boshlash
- `/help` - Yordam
- `/convert` - Valyuta konvertatsiyasi
- `/rates` - Joriy kurslar
- `/alert` - Kurs ogohlantirishi sozlash
- `/my_alerts` - Mening ogohlantirishlarim
- `/favorites` - Sevimli juftliklar
- `/history` - Konvertatsiya tarixi
- `/stats` - Statistika
- `/subscribe` - Kunlik hisobotga obuna bo'lish
- `/unsubscribe` - Obunani bekor qilish

### Misollar

**Konvertatsiya:**
```
100 USD
500 ming so'm
50 dollar
```

**Ogohlantirish sozlash:**
1. `/alert` buyrug'ini bosing
2. Valyuta juftligini tanlang
3. Narx chegarasini kiriting
4. Yo'nalishni tanlang (Yuqoriga/Pastga)

## 🌐 Serverga Deploy

Batafsil ko'rsatma: [DEPLOY.md](DEPLOY.md)

### Tezkor Start

```bash
# Serverga kirish
ssh root@your-server-ip

# Bot papkasiga o'tish
cd /root/tg_botim

# Avtomatik o'rnatish
chmod +x install.sh
./install.sh
```

Bot endi 24/7 ishlaydi! ✅

## 📁 Loyiha Strukturasi

```
tg_botim/
├── bot.py                 # Asosiy bot fayli
├── database.py            # Database operatsiyalari
├── currency_api.py        # Valyuta API integratsiyasi
├── config.py              # Konfiguratsiya
├── requirements.txt       # Python paketlari
├── .env.example           # Environment variables misoli
├── .gitignore            # Git ignore fayli
├── currency_bot.service   # Systemd service fayli
├── install.sh            # Avtomatik o'rnatish skripti
├── start_bot.sh          # Botni ishga tushirish skripti
├── check_bot.sh          # Bot holatini tekshirish
├── DEPLOY.md             # Deploy ko'rsatmasi
├── QUICK_START.md        # Tezkor start
├── GITHUB_SETUP.md       # GitHub setup ko'rsatmasi
└── README.md             # Bu fayl
```

## 🔧 Texnik Ma'lumotlar

- **Framework**: aiogram 3.23+ (async Telegram Bot framework)
- **Database**: SQLite (Python standard library)
- **API**: O'zbekiston Markaziy Banki API (CBU)
- **Language**: Python 3.8+
- **Architecture**: Async/await, FSM (Finite State Machine)

## 📝 License

MIT License - Batafsil: [LICENSE](LICENSE)

## 👤 Muallif

Sizning ismingiz

## 🤝 Yordam

Agar muammo bo'lsa:
- [Issues](https://github.com/YOUR_USERNAME/currency-bot/issues) oching
- Yoki email orqali bog'laning

## 🙏 Minnatdorchilik

- [aiogram](https://docs.aiogram.dev/) - Telegram Bot framework
- [O'zbekiston Markaziy Banki](https://cbu.uz) - Valyuta kurslari API

---

⭐ Agar loyiha foydali bo'lsa, yulduzcha qo'shing!
