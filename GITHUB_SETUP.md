# 📦 GitHub ga Yuklash Ko'rsatmasi

## 1. GitHub Repository Yaratish

### GitHub da yangi repository yaratish:

1. GitHub.com ga kiring
2. "New repository" tugmasini bosing
3. Repository nomini kiriting (masalan: `currency-bot`)
4. Description: "Tezkor Valyuta Konvertori va Ogohlantirish Boti"
5. **Private** yoki **Public** tanlang
6. "Initialize with README" ni **o'chiring** (bizda allaqachon bor)
7. "Create repository" tugmasini bosing

## 2. Lokal Git Repository Yaratish

### Windows PowerShell yoki CMD da:

```powershell
# Bot papkasiga o'tish
cd C:\Users\User\Desktop\tg_botim

# Git o'rnatilganligini tekshirish
git --version

# Agar Git yo'q bo'lsa, o'rnating:
# https://git-scm.com/download/win

# Git repository yaratish
git init

# Barcha fayllarni qo'shish
git add .

# Birinchi commit
git commit -m "Initial commit: Currency converter bot"

# GitHub repository ga ulash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Branch nomini main ga o'zgartirish
git branch -M main

# GitHub ga yuklash
git push -u origin main
```

## 3. .env Faylini GitHub ga Yuklamaslik

`.gitignore` faylida `.env` allaqachon bor, lekin tekshirib ko'ring:

```bash
# .gitignore faylida quyidagilar bo'lishi kerak:
.env
*.db
venv/
__pycache__/
*.log
```

## 4. GitHub Secrets (Agar CI/CD ishlatmoqchi bo'lsangiz)

Agar avtomatik deploy ishlatmoqchi bo'lsangiz:

1. GitHub repository ga kiring
2. **Settings** > **Secrets and variables** > **Actions**
3. Quyidagi secretlarni qo'shing:
   - `BOT_TOKEN` - Bot token
   - `HOST` - Server IP
   - `USERNAME` - Server username (root)
   - `SSH_KEY` - SSH private key

## 5. Fayllarni Yangilash

Keyinchalik o'zgarishlarni yuklash:

```bash
# O'zgarishlarni ko'rish
git status

# Barcha o'zgarishlarni qo'shish
git add .

# Commit qilish
git commit -m "Description of changes"

# GitHub ga yuklash
git push
```

## 6. GitHub dan Serverga Yuklash

Serverda:

```bash
# Birinchi marta
cd /root
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git tg_botim
cd tg_botim

# .env faylini yaratish
nano .env
# BOT_TOKEN va boshqa sozlamalarni kiriting

# O'rnatish
chmod +x install.sh
./install.sh
```

Keyinchalik yangilash:

```bash
cd /root/tg_botim
git pull
source venv/bin/activate
pip install -r requirements.txt --upgrade
sudo systemctl restart currency_bot
```

## 7. Xavfsizlik

⚠️ **MUHIM:** Quyidagilarni GitHub ga **YUKLAMANG**:

- ❌ `.env` fayli (bot token bor!)
- ❌ `bot_database.db` (ma'lumotlar bazasi)
- ❌ `venv/` papkasi (virtual environment)
- ❌ `*.log` fayllari

Bular `.gitignore` da bor, lekin tekshirib ko'ring:

```bash
# Tekshirish
git status

# Agar .env yoki .db fayllari ko'rsatilsa:
git rm --cached .env
git rm --cached *.db
git commit -m "Remove sensitive files"
```

## 8. README.md ni Yangilash

`README.md` faylini o'zingizga moslashtiring:

- Bot haqida ma'lumot
- O'rnatish ko'rsatmasi
- Foydalanish ko'rsatmasi
- Muallif ma'lumotlari

## 9. GitHub Actions (Ixtiyoriy)

Agar avtomatik test va deploy ishlatmoqchi bo'lsangiz:

1. `.github/workflows/deploy.yml` fayli allaqachon yaratilgan
2. GitHub Secrets ni sozlang (yuqorida ko'rsatilgan)
3. Push qiling - avtomatik deploy ishlaydi

## 10. Tekshirish

GitHub repository ga kiring va quyidagilarni tekshiring:

- ✅ Barcha kod fayllari bor
- ✅ README.md bor
- ✅ requirements.txt bor
- ❌ .env fayli yo'q (yaxshi!)
- ❌ bot_database.db yo'q (yaxshi!)
- ❌ venv/ papkasi yo'q (yaxshi!)

---

**Muvaffaqiyat! Bot endi GitHub da! 🎉**

