# Bot Setup Guide

## Quick Start

1. **Install Python 3.8+** (if not already installed)

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create `.env` file:**
   Create a file named `.env` in the project root with the following content:
   ```
   BOT_TOKEN=your_bot_token_here
   AFFILIATE_LINK=https://your-affiliate-link.com
   ```

4. **Get Bot Token:**
   - Open Telegram and search for [@BotFather](https://t.me/BotFather)
   - Send `/newbot` command
   - Follow the instructions to create your bot
   - Copy the token and paste it in `.env` file

5. **Run the bot:**
   ```bash
   python bot.py
   ```

## Environment Variables

- `BOT_TOKEN` (required): Your Telegram bot token from @BotFather
- `AFFILIATE_LINK` (optional): Your affiliate link for advertising

## Testing

After starting the bot:
1. Open Telegram and search for your bot
2. Send `/start` command
3. Try converting: `100 USD`
4. Set up an alert: `/alert`

## Troubleshooting

**Bot doesn't start:**
- Check if BOT_TOKEN is set correctly in `.env`
- Make sure all dependencies are installed: `pip install -r requirements.txt`

**Database errors:**
- The database file (`bot_database.db`) will be created automatically on first run
- Make sure the bot has write permissions in the directory

**API errors:**
- The bot uses free-tier APIs which may have rate limits
- Fallback rates will be used if API requests fail

