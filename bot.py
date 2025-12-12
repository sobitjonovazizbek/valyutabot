"""
Tezkor Valyuta Konvertori va Ogohlantirish Boti
Fast Currency Converter and Alert Bot for Uzbekistan
"""

import asyncio
import logging
import os
from datetime import datetime, time
from typing import Optional

from aiogram import Bot, Dispatcher, types
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    InlineKeyboardButton, InlineKeyboardMarkup, 
    ReplyKeyboardMarkup, ReplyKeyboardRemove, KeyboardButton
)
from aiogram.exceptions import TelegramAPIError

from config import AFFILIATE_LINK, BOT_TOKEN
from currency_api import CurrencyAPI
from database import Database

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize bot and dispatcher
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Initialize database and currency API
db = Database()
currency_api = CurrencyAPI()

# FSM States for Alert Setup
class AlertStates(StatesGroup):
    waiting_for_pair = State()
    waiting_for_threshold = State()
    waiting_for_direction = State()


# FSM States for Conversion
class ConversionStates(StatesGroup):
    waiting_for_amount = State()


# Currency pairs mapping
CURRENCY_PAIRS = {
    'USD/UZS': ('USD', 'UZS'),
    'EUR/UZS': ('EUR', 'UZS'),
    'RUB/UZS': ('RUB', 'UZS'),
    'KZT/UZS': ('KZT', 'UZS'),
    'USD/EUR': ('USD', 'EUR'),
    'EUR/USD': ('EUR', 'USD'),
}

CURRENCY_NAMES = {
    'USD': ['usd', 'dollar', 'dollars', '$', 'доллар'],
    'EUR': ['eur', 'euro', 'euros', '€', 'евро'],
    'RUB': ['rub', 'ruble', 'rubles', '₽', 'рубль'],
    'KZT': ['kzt', 'tenge', 'тенге'],
    'UZS': ['uzs', 'so\'m', 'som', 'sum', 'ming', 'млн', 'сум'],
}

CURRENCY_FLAGS = {
    'USD': '🇺🇸',
    'EUR': '🇪🇺',
    'RUB': '🇷🇺',
    'KZT': '🇰🇿',
    'UZS': '🇺🇿',
}


def get_affiliate_footer() -> str:
    """Return affiliate link footer"""
    return f"\n\n💰 Valyutani eng yaxshi kursda almashtiring: {AFFILIATE_LINK}"


def create_main_keyboard() -> ReplyKeyboardMarkup:
    """Create main reply keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="💱 Konvertatsiya"),
                KeyboardButton(text="📊 Kurslar"),
            ],
            [
                KeyboardButton(text="🔔 Ogohlantirishlar"),
                KeyboardButton(text="⭐ Sevimlilar"),
            ],
            [
                KeyboardButton(text="📜 Tarix"),
                KeyboardButton(text="📈 Statistika"),
            ],
            [
                KeyboardButton(text="⚙️ Sozlamalar"),
                KeyboardButton(text="ℹ️ Yordam"),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Miqdorni kiriting yoki tugmani bosing..."
    )
    return keyboard


def parse_amount_and_currencies(text: str) -> Optional[tuple]:
    """Parse user input to extract amount and currencies"""
    text = text.upper().strip()
    
    # Try to extract amount
    amount_str = ''
    for char in text:
        if char.isdigit() or char in ['.', ',', ' ']:
            amount_str += char
        else:
            break
    
    # Clean amount string
    amount_str = amount_str.replace(' ', '').replace(',', '.')
    try:
        amount = float(amount_str)
    except ValueError:
        return None
    
    # Find currencies in text
    found_currencies = []
    text_upper = text.upper()
    
    for currency, aliases in CURRENCY_NAMES.items():
        for alias in aliases:
            if alias.upper() in text_upper:
                found_currencies.append(currency)
                break
    
    # If only one currency found, assume conversion to/from UZS
    if len(found_currencies) == 1:
        if found_currencies[0] == 'UZS':
            # UZS to USD (default)
            return (amount, 'UZS', 'USD')
        else:
            # Other currency to UZS
            return (amount, found_currencies[0], 'UZS')
    elif len(found_currencies) >= 2:
        return (amount, found_currencies[0], found_currencies[1])
    
    return None


def create_currency_keyboard(favorites: list = None) -> InlineKeyboardMarkup:
    """Create inline keyboard for currency selection"""
    buttons = []
    
    # Add favorites first if any
    if favorites:
        fav_buttons = []
        for pair in favorites[:4]:  # Max 4 favorites
            from_curr, to_curr = pair.split('/')
            fav_buttons.append(
                InlineKeyboardButton(
                    text=f"⭐ {pair}",
                    callback_data=f"convert_pair_{pair}"
                )
            )
        if fav_buttons:
            buttons.append(fav_buttons)
            buttons.append([])  # Separator
    
    # Standard pairs
    buttons.extend([
        [
            InlineKeyboardButton(text="🇺🇸 USD → UZS", callback_data="convert_pair_USD/UZS"),
            InlineKeyboardButton(text="🇪🇺 EUR → UZS", callback_data="convert_pair_EUR/UZS"),
        ],
        [
            InlineKeyboardButton(text="🇷🇺 RUB → UZS", callback_data="convert_pair_RUB/UZS"),
            InlineKeyboardButton(text="🇰🇿 KZT → UZS", callback_data="convert_pair_KZT/UZS"),
        ],
        [
            InlineKeyboardButton(text="🇺🇿 UZS → USD", callback_data="convert_pair_UZS/USD"),
            InlineKeyboardButton(text="🇺🇿 UZS → EUR", callback_data="convert_pair_UZS/EUR"),
        ],
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def create_alert_pair_keyboard() -> InlineKeyboardMarkup:
    """Create inline keyboard for alert pair selection"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="USD/UZS", callback_data="alert_pair_USD/UZS"),
            InlineKeyboardButton(text="EUR/UZS", callback_data="alert_pair_EUR/UZS"),
        ],
        [
            InlineKeyboardButton(text="RUB/UZS", callback_data="alert_pair_RUB/UZS"),
            InlineKeyboardButton(text="KZT/UZS", callback_data="alert_pair_KZT/UZS"),
        ],
    ])
    return keyboard


def create_direction_keyboard() -> InlineKeyboardMarkup:
    """Create inline keyboard for alert direction"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📈 Yuqoriga chiqsa", callback_data="alert_dir_UP")],
        [InlineKeyboardButton(text="📉 Pastga tushsa", callback_data="alert_dir_DOWN")],
    ])
    return keyboard


def create_alerts_list_keyboard(alerts: list) -> InlineKeyboardMarkup:
    """Create keyboard for listing alerts with delete option"""
    buttons = []
    for alert in alerts:
        buttons.append([
            InlineKeyboardButton(
                text=f"❌ {alert['currency_pair']} - {alert['threshold']:,.2f}",
                callback_data=f"delete_alert_{alert['id']}"
            )
        ])
    buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def create_conversion_result_keyboard(from_curr: str, to_curr: str, pair: str) -> InlineKeyboardMarkup:
    """Create keyboard with actions after conversion"""
    pair_exists = db.is_favorite if hasattr(db, 'is_favorite') else lambda uid, p: False
    
    fav_text = "⭐ Qo'shish" if not pair_exists(0, pair) else "⭐ Olib tashlash"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔄 Qayta konvertatsiya", callback_data="convert_again"),
            InlineKeyboardButton(text="📊 Barcha kurslar", callback_data="show_all_rates"),
        ],
        [
            InlineKeyboardButton(text=fav_text, callback_data=f"toggle_fav_{pair}"),
            InlineKeyboardButton(text="📤 Ulashish", callback_data=f"share_conversion"),
        ],
    ])
    return keyboard


# Command Handlers
@dp.message(Command('start'))
async def cmd_start(message: types.Message):
    """Handle /start command"""
    db.update_user_activity(message.from_user.id)
    
    welcome_text = (
        "👋 Assalomu alaykum! Tezkor Valyuta Konvertori va Ogohlantirish Botiga xush kelibsiz!\n\n"
        "Bu bot orqali siz:\n"
        "• 💱 Valyuta kurslarini tezda konvertatsiya qilishingiz mumkin\n"
        "• 🔔 Kurs ogohlantirishlarini sozlashingiz mumkin\n"
        "• 📊 Kunlik valyuta kurslarini olishingiz mumkin\n"
        "• ⭐ Sevimli juftliklarni saqlashingiz mumkin\n"
        "• 📜 Konvertatsiya tarixini ko'rishingiz mumkin\n\n"
        "Quyidagi tugmalardan foydalaning yoki miqdorni kiriting (masalan: 100 USD)"
    )
    await message.answer(
        welcome_text + get_affiliate_footer(),
        reply_markup=create_main_keyboard()
    )


@dp.message(Command('help'))
async def cmd_help(message: types.Message):
    """Handle /help command"""
    help_text = (
        "📖 Bot buyruqlari va funksiyalar:\n\n"
        "💱 **Konvertatsiya:**\n"
        "• /convert - Konvertatsiya qilish\n"
        "• Yoki shunchaki yozing: 100 USD, 500 ming so'm\n\n"
        "📊 **Kurslar:**\n"
        "• /rates - Joriy kurslarni ko'rish\n\n"
        "🔔 **Ogohlantirishlar:**\n"
        "• /alert - Yangi ogohlantirish sozlash\n"
        "• /my_alerts - Mening ogohlantirishlarim\n\n"
        "⭐ **Sevimlilar:**\n"
        "• /favorites - Sevimli juftliklar\n\n"
        "📜 **Tarix:**\n"
        "• /history - Konvertatsiya tarixi\n\n"
        "📈 **Statistika:**\n"
        "• /stats - Foydalanuvchi statistikasi\n\n"
        "⚙️ **Sozlamalar:**\n"
        "• /subscribe - Kunlik hisobotga obuna bo'lish\n"
        "• /unsubscribe - Obunani bekor qilish\n\n"
        "💡 **Misollar:**\n"
        "• 100 USD\n"
        "• 50 dollar\n"
        "• 500 ming so'm\n"
        "• 100$"
    )
    await message.answer(help_text + get_affiliate_footer())


@dp.message(lambda m: m.text == "💱 Konvertatsiya")
async def handle_convert_button(message: types.Message, state: FSMContext):
    """Handle convert button"""
    await cmd_convert(message, state)


@dp.message(lambda m: m.text == "📊 Kurslar")
async def handle_rates_button(message: types.Message):
    """Handle rates button"""
    await cmd_rates(message)


@dp.message(lambda m: m.text == "🔔 Ogohlantirishlar")
async def handle_alerts_button(message: types.Message):
    """Handle alerts button"""
    await cmd_my_alerts(message)


@dp.message(lambda m: m.text == "⭐ Sevimlilar")
async def handle_favorites_button(message: types.Message):
    """Handle favorites button"""
    await cmd_favorites(message)


@dp.message(lambda m: m.text == "📜 Tarix")
async def handle_history_button(message: types.Message):
    """Handle history button"""
    await cmd_history(message)


@dp.message(lambda m: m.text == "📈 Statistika")
async def handle_stats_button(message: types.Message):
    """Handle stats button"""
    await cmd_stats(message)


@dp.message(lambda m: m.text == "⚙️ Sozlamalar")
async def handle_settings_button(message: types.Message):
    """Handle settings button"""
    await cmd_settings(message)


@dp.message(lambda m: m.text == "ℹ️ Yordam")
async def handle_help_button(message: types.Message):
    """Handle help button"""
    await cmd_help(message)


@dp.message(Command('rates'))
async def cmd_rates(message: types.Message):
    """Show current exchange rates"""
    db.update_user_activity(message.from_user.id)
    
    try:
        rates = await currency_api.get_rates()
        if not rates:
            await message.answer("❌ Kurslarni olishda xatolik yuz berdi. Iltimos, keyinroq qayta urinib ko'ring.")
            return
        
        rates_text = "💱 Joriy valyuta kurslari:\n\n"
        rates_text += f"🇺🇸 USD/UZS: {rates.get('USD', 'N/A'):,.2f}\n"
        rates_text += f"🇪🇺 EUR/UZS: {rates.get('EUR', 'N/A'):,.2f}\n"
        rates_text += f"🇷🇺 RUB/UZS: {rates.get('RUB', 'N/A'):,.2f}\n"
        rates_text += f"🇰🇿 KZT/UZS: {rates.get('KZT', 'N/A'):,.2f}\n"
        rates_text += f"\n⏰ Vaqt: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Yangilash", callback_data="refresh_rates")],
            [InlineKeyboardButton(text="💱 Konvertatsiya qilish", callback_data="convert_from_rates")],
        ])
        
        await message.answer(rates_text + get_affiliate_footer(), reply_markup=keyboard)
    except Exception as e:
        logger.error(f"Error fetching rates: {e}")
        await message.answer("❌ Kurslarni olishda xatolik yuz berdi.")


@dp.message(Command('convert'))
async def cmd_convert(message: types.Message, state: FSMContext):
    """Handle /convert command"""
    db.update_user_activity(message.from_user.id)
    
    favorites = db.get_favorites(message.from_user.id)
    await message.answer(
        "💱 Valyuta konvertatsiyasi\n\n"
        "Miqdorni kiriting yoki juftlikni tanlang:",
        reply_markup=create_currency_keyboard(favorites)
    )
    await state.set_state(ConversionStates.waiting_for_amount)


@dp.callback_query(lambda c: c.data and c.data.startswith('convert_pair_'))
async def handle_pair_selection(callback: types.CallbackQuery, state: FSMContext):
    """Handle currency pair selection"""
    pair = callback.data.replace('convert_pair_', '')
    await state.update_data(selected_pair=pair)
    
    await callback.message.edit_text(
        f"✅ Juftlik tanlandi: {pair}\n\n"
        f"Endi miqdorni kiriting:"
    )
    await state.set_state(ConversionStates.waiting_for_amount)
    await callback.answer()


@dp.message(ConversionStates.waiting_for_amount)
async def process_conversion(message: types.Message, state: FSMContext):
    """Process currency conversion"""
    try:
        data = await state.get_data()
        selected_pair = data.get('selected_pair')
        
        if selected_pair:
            # Pair was selected, now get amount
            try:
                amount = float(message.text.replace(',', '.').replace(' ', ''))
                from_curr, to_curr = CURRENCY_PAIRS.get(selected_pair, (None, None))
                if not from_curr or not to_curr:
                    await message.answer("❌ Noto'g'ri juftlik.")
                    await state.clear()
                    return
            except ValueError:
                await message.answer("❌ Noto'g'ri miqdor. Iltimos, raqam kiriting.")
                return
        else:
            # Parse from text
            parsed = parse_amount_and_currencies(message.text)
            
            if not parsed:
                await message.answer(
                    "❌ Noto'g'ri format. Iltimos, miqdorni kiriting:\n"
                    "Masalan: 100 USD yoki 500 ming so'm"
                )
                return
            
            amount, from_currency, to_currency = parsed
            from_curr, to_curr = from_currency, to_currency
        
        # Get rates
        rates = await currency_api.get_rates()
        if not rates:
            await message.answer("❌ Kurslarni olishda xatolik yuz berdi.")
            await state.clear()
            return
        
        # Perform conversion
        result = currency_api.convert(amount, from_curr, to_curr, rates)
        
        if result is None:
            await message.answer("❌ Konvertatsiya qilishda xatolik yuz berdi.")
            await state.clear()
            return
        
        # Calculate the exchange rate
        exchange_rate = result / amount if amount > 0 else 0
        
        # Save to history
        db.add_conversion_history(
            message.from_user.id, amount, from_curr, to_curr, result, exchange_rate
        )
        
        pair_str = f"{from_curr}/{to_curr}"
        result_text = (
            f"💱 Konvertatsiya natijasi:\n\n"
            f"{CURRENCY_FLAGS.get(from_curr, '')} {amount:,.2f} {from_curr} = "
            f"{CURRENCY_FLAGS.get(to_curr, '')} {result:,.2f} {to_curr}\n\n"
            f"📊 Kurs: 1 {from_curr} = {exchange_rate:,.2f} {to_curr}\n"
            f"⏰ {datetime.now().strftime('%H:%M:%S')}"
        )
        
        keyboard = create_conversion_result_keyboard(from_curr, to_curr, pair_str)
        
        await message.answer(result_text + get_affiliate_footer(), reply_markup=keyboard)
        await state.clear()
        
    except Exception as e:
        logger.error(f"Error in conversion: {e}")
        await message.answer("❌ Xatolik yuz berdi. Iltimos, qayta urinib ko'ring.")
        await state.clear()


@dp.message(Command('alert'))
async def cmd_alert(message: types.Message, state: FSMContext):
    """Handle /alert command - start alert setup"""
    db.update_user_activity(message.from_user.id)
    
    await message.answer(
        "🔔 Kurs ogohlantirishi sozlash\n\n"
        "Qaysi valyuta juftligini kuzatmoqchisiz?",
        reply_markup=create_alert_pair_keyboard()
    )
    await state.set_state(AlertStates.waiting_for_pair)


@dp.callback_query(AlertStates.waiting_for_pair)
async def process_alert_pair(callback: types.CallbackQuery, state: FSMContext):
    """Process alert pair selection"""
    if not callback.data or not callback.data.startswith('alert_pair_'):
        return
    
    pair = callback.data.replace('alert_pair_', '')
    await state.update_data(pair=pair)
    
    await callback.message.edit_text(
        f"✅ Juftlik tanlandi: {pair}\n\n"
        f"Endi narx chegarasini kiriting (masalan: 12500):"
    )
    await state.set_state(AlertStates.waiting_for_threshold)
    await callback.answer()


@dp.message(AlertStates.waiting_for_threshold)
async def process_alert_threshold(message: types.Message, state: FSMContext):
    """Process alert threshold"""
    try:
        threshold = float(message.text.replace(',', '.').replace(' ', ''))
        await state.update_data(threshold=threshold)
        
        await message.answer(
            "✅ Narx chegarasi saqlandi.\n\n"
            "Ogohlantirish qachon yuborilsin?",
            reply_markup=create_direction_keyboard()
        )
        await state.set_state(AlertStates.waiting_for_direction)
    except ValueError:
        await message.answer("❌ Noto'g'ri format. Iltimos, raqam kiriting (masalan: 12500):")


@dp.callback_query(AlertStates.waiting_for_direction)
async def process_alert_direction(callback: types.CallbackQuery, state: FSMContext):
    """Process alert direction and save alert"""
    if not callback.data or not callback.data.startswith('alert_dir_'):
        return
    
    direction = callback.data.replace('alert_dir_', '')
    data = await state.get_data()
    
    pair = data.get('pair')
    threshold = data.get('threshold')
    
    # Save alert to database
    db.add_alert(
        user_id=callback.from_user.id,
        currency_pair=pair,
        threshold=threshold,
        direction=direction
    )
    db.increment_alert_count(callback.from_user.id)
    
    direction_text = "yuqoriga chiqsa" if direction == "UP" else "pastga tushsa"
    
    await callback.message.edit_text(
        f"✅ Ogohlantirish sozlandi!\n\n"
        f"Juftlik: {pair}\n"
        f"Chegara: {threshold:,.2f}\n"
        f"Yo'nalish: {direction_text}\n\n"
        f"Bot sizni kurs {direction_text} {threshold:,.2f} ga yetganda ogohlantiradi."
    )
    
    await state.clear()
    await callback.answer()


@dp.message(Command('my_alerts'))
async def cmd_my_alerts(message: types.Message):
    """Show user's active alerts"""
    db.update_user_activity(message.from_user.id)
    
    alerts = db.get_user_alerts(message.from_user.id)
    
    if not alerts:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="➕ Yangi ogohlantirish", callback_data="new_alert")],
        ])
        await message.answer(
            "ℹ️ Sizda faol ogohlantirishlar yo'q.\n\n"
            "Yangi ogohlantirish sozlash uchun tugmani bosing yoki /alert buyrug'ini bosing.",
            reply_markup=keyboard
        )
        return
    
    alerts_text = "🔔 Sizning ogohlantirishlaringiz:\n\n"
    for i, alert in enumerate(alerts, 1):
        direction_text = "📈 Yuqoriga chiqsa" if alert['direction'] == 'UP' else "📉 Pastga tushsa"
        alerts_text += (
            f"{i}. {alert['currency_pair']}\n"
            f"   Chegara: {alert['threshold']:,.2f}\n"
            f"   {direction_text}\n\n"
        )
    
    keyboard = create_alerts_list_keyboard(alerts)
    await message.answer(alerts_text, reply_markup=keyboard)


@dp.callback_query(lambda c: c.data and c.data.startswith('delete_alert_'))
async def handle_delete_alert(callback: types.CallbackQuery):
    """Handle alert deletion"""
    alert_id = int(callback.data.replace('delete_alert_', ''))
    db.remove_alert(alert_id)
    
    await callback.answer("✅ Ogohlantirish o'chirildi!", show_alert=True)
    
    # Refresh alerts list
    alerts = db.get_user_alerts(callback.from_user.id)
    if not alerts:
        await callback.message.edit_text("ℹ️ Sizda faol ogohlantirishlar yo'q.")
    else:
        alerts_text = "🔔 Sizning ogohlantirishlaringiz:\n\n"
        for i, alert in enumerate(alerts, 1):
            direction_text = "📈 Yuqoriga chiqsa" if alert['direction'] == 'UP' else "📉 Pastga tushsa"
            alerts_text += (
                f"{i}. {alert['currency_pair']}\n"
                f"   Chegara: {alert['threshold']:,.2f}\n"
                f"   {direction_text}\n\n"
            )
        keyboard = create_alerts_list_keyboard(alerts)
        await callback.message.edit_text(alerts_text, reply_markup=keyboard)


@dp.message(Command('favorites'))
async def cmd_favorites(message: types.Message):
    """Show and manage favorites"""
    db.update_user_activity(message.from_user.id)
    
    favorites = db.get_favorites(message.from_user.id)
    
    if not favorites:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="USD/UZS", callback_data="add_fav_USD/UZS"),
                InlineKeyboardButton(text="EUR/UZS", callback_data="add_fav_EUR/UZS"),
            ],
            [
                InlineKeyboardButton(text="RUB/UZS", callback_data="add_fav_RUB/UZS"),
                InlineKeyboardButton(text="KZT/UZS", callback_data="add_fav_KZT/UZS"),
            ],
        ])
        await message.answer(
            "⭐ Sevimli juftliklar\n\n"
            "Sizda hali sevimli juftliklar yo'q. Quyidagilardan birini tanlang:",
            reply_markup=keyboard
        )
        return
    
    fav_text = "⭐ Sizning sevimli juftliklaringiz:\n\n"
    buttons = []
    for pair in favorites:
        fav_text += f"• {pair}\n"
        buttons.append([
            InlineKeyboardButton(
                text=f"❌ {pair}",
                callback_data=f"remove_fav_{pair}"
            )
        ])
    
    buttons.append([InlineKeyboardButton(text="➕ Qo'shish", callback_data="add_favorite")])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(fav_text, reply_markup=keyboard)


@dp.callback_query(lambda c: c.data and c.data.startswith('add_fav_'))
async def handle_add_favorite(callback: types.CallbackQuery):
    """Handle adding favorite"""
    pair = callback.data.replace('add_fav_', '')
    if db.add_favorite(callback.from_user.id, pair):
        await callback.answer(f"✅ {pair} sevimlilariga qo'shildi!", show_alert=True)
    else:
        await callback.answer("⚠️ Bu juftlik allaqachon sevimlilarda!", show_alert=True)


@dp.callback_query(lambda c: c.data and c.data.startswith('remove_fav_'))
async def handle_remove_favorite(callback: types.CallbackQuery):
    """Handle removing favorite"""
    pair = callback.data.replace('remove_fav_', '')
    db.remove_favorite(callback.from_user.id, pair)
    await callback.answer(f"✅ {pair} sevimlilardan olib tashlandi!", show_alert=True)
    
    # Refresh favorites
    favorites = db.get_favorites(callback.from_user.id)
    if not favorites:
        await callback.message.edit_text("⭐ Sizda sevimli juftliklar yo'q.")
    else:
        fav_text = "⭐ Sizning sevimli juftliklaringiz:\n\n"
        buttons = []
        for fav_pair in favorites:
            fav_text += f"• {fav_pair}\n"
            buttons.append([
                InlineKeyboardButton(
                    text=f"❌ {fav_pair}",
                    callback_data=f"remove_fav_{fav_pair}"
                )
            ])
        buttons.append([InlineKeyboardButton(text="➕ Qo'shish", callback_data="add_favorite")])
        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
        await callback.message.edit_text(fav_text, reply_markup=keyboard)


@dp.message(Command('history'))
async def cmd_history(message: types.Message):
    """Show conversion history"""
    db.update_user_activity(message.from_user.id)
    
    history = db.get_conversion_history(message.from_user.id, limit=10)
    
    if not history:
        await message.answer("📜 Sizda hali konvertatsiya tarixi yo'q.")
        return
    
    history_text = "📜 Oxirgi konvertatsiyalar:\n\n"
    for i, conv in enumerate(history, 1):
        date_str = conv['created_at'][:16] if isinstance(conv['created_at'], str) else conv['created_at']
        history_text += (
            f"{i}. {conv['amount']:,.2f} {conv['from_currency']} → "
            f"{conv['result']:,.2f} {conv['to_currency']}\n"
            f"   Kurs: {conv['rate']:,.2f} | {date_str}\n\n"
        )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Tozalash", callback_data="clear_history")],
    ])
    
    await message.answer(history_text, reply_markup=keyboard)


@dp.message(Command('stats'))
async def cmd_stats(message: types.Message):
    """Show user statistics"""
    db.update_user_activity(message.from_user.id)
    
    stats = db.get_user_stats(message.from_user.id)
    alerts = db.get_user_alerts(message.from_user.id)
    favorites = db.get_favorites(message.from_user.id)
    history = db.get_conversion_history(message.from_user.id, limit=1)
    
    if stats:
        stats_text = "📈 Sizning statistikangiz:\n\n"
        stats_text += f"💱 Jami konvertatsiyalar: {stats.get('total_conversions', 0)}\n"
        stats_text += f"🔔 Faol ogohlantirishlar: {len(alerts)}\n"
        stats_text += f"⭐ Sevimli juftliklar: {len(favorites)}\n"
        
        if history:
            stats_text += f"\n📅 Oxirgi faollik: {history[0]['created_at'][:16] if isinstance(history[0]['created_at'], str) else history[0]['created_at']}"
        
        await message.answer(stats_text + get_affiliate_footer())
    else:
        await message.answer("📈 Statistika hali mavjud emas. Botdan foydalanishni boshlang!")


@dp.message(Command('settings'))
async def cmd_settings(message: types.Message):
    """Show settings"""
    db.update_user_activity(message.from_user.id)
    
    is_subscribed = db.is_subscribed(message.from_user.id)
    
    settings_text = "⚙️ Sozlamalar:\n\n"
    settings_text += f"📧 Kunlik hisobot: {'✅ Faol' if is_subscribed else '❌ Nofaol'}\n\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📧 Obuna bo'lish" if not is_subscribed else "📧 Obunani bekor qilish",
                callback_data="toggle_subscription"
            )
        ],
        [InlineKeyboardButton(text="🔙 Asosiy menyu", callback_data="back_to_main")],
    ])
    
    await message.answer(settings_text, reply_markup=keyboard)


@dp.message(Command('subscribe'))
async def cmd_subscribe(message: types.Message):
    """Subscribe to daily rate reports"""
    db.subscribe_user(message.from_user.id)
    await message.answer(
        "✅ Siz kunlik valyuta kurslari hisobotiga obuna bo'ldingiz!\n\n"
        "Har kuni soat 10:00 da (Toshkent vaqti) sizga joriy kurslar yuboriladi."
        + get_affiliate_footer()
    )


@dp.message(Command('unsubscribe'))
async def cmd_unsubscribe(message: types.Message):
    """Unsubscribe from daily rate reports"""
    db.unsubscribe_user(message.from_user.id)
    await message.answer("❌ Siz kunlik hisobotdan chiqdingiz.")


@dp.callback_query(lambda c: c.data == 'toggle_subscription')
async def handle_toggle_subscription(callback: types.CallbackQuery):
    """Toggle subscription"""
    is_subscribed = db.is_subscribed(callback.from_user.id)
    
    if is_subscribed:
        db.unsubscribe_user(callback.from_user.id)
        text = "❌ Obuna bekor qilindi."
        status_text = "❌ Nofaol"
    else:
        db.subscribe_user(callback.from_user.id)
        text = "✅ Obuna faollashtirildi!"
        status_text = "✅ Faol"
    
    await callback.answer(text, show_alert=True)
    
    settings_text = "⚙️ Sozlamalar:\n\n"
    settings_text += f"📧 Kunlik hisobot: {status_text}\n\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📧 Obuna bo'lish" if not is_subscribed else "📧 Obunani bekor qilish",
                callback_data="toggle_subscription"
            )
        ],
        [InlineKeyboardButton(text="🔙 Asosiy menyu", callback_data="back_to_main")],
    ])
    
    try:
        await callback.message.edit_text(settings_text, reply_markup=keyboard)
    except Exception as e:
        logger.error(f"Error editing message: {e}")
        await callback.message.answer(settings_text, reply_markup=keyboard)


# Handle natural language conversion requests (must be last to not block other handlers)
@dp.message()
async def handle_text(message: types.Message):
    """Handle natural language conversion requests"""
    # Skip if it's a command
    if message.text and message.text.startswith('/'):
        return
    
    # Skip if it's a button (handled by specific handlers above)
    if message.text in [
        "💱 Konvertatsiya", "📊 Kurslar", "🔔 Ogohlantirishlar",
        "⭐ Sevimlilar", "📜 Tarix", "📈 Statistika", "⚙️ Sozlamalar", "ℹ️ Yordam"
    ]:
        return
    
    # Skip if no text
    if not message.text:
        return
    
    db.update_user_activity(message.from_user.id)
    
    parsed = parse_amount_and_currencies(message.text)
    
    if parsed:
        amount, from_currency, to_currency = parsed
        
        # Show quick conversion options
        buttons = [
            InlineKeyboardButton(
                text=f"{from_currency} → {to_currency}",
                callback_data=f"quick_convert_{amount}_{from_currency}_{to_currency}"
            )
        ]
        
        # Add other common conversions
        if from_currency == 'UZS':
            buttons.append(
                InlineKeyboardButton(
                    text="UZS → EUR",
                    callback_data=f"quick_convert_{amount}_UZS_EUR"
                )
            )
        elif from_currency in ['USD', 'EUR']:
            buttons.append(
                InlineKeyboardButton(
                    text=f"{from_currency} → UZS",
                    callback_data=f"quick_convert_{amount}_{from_currency}_UZS"
                )
            )
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[buttons])
        
        await message.answer(
            f"💱 {amount:,.2f} {from_currency} ni qaysi valyutaga konvertatsiya qilmoqchisiz?",
            reply_markup=keyboard
        )
    else:
        # Show help if input is not recognized
        await message.answer(
            "❓ Nima qilmoqchisiz?\n\n"
            "Valyuta konvertatsiyasi uchun miqdorni kiriting:\n"
            "• 100 USD\n"
            "• 500 ming so'm\n\n"
            "Yoki quyidagi tugmalardan foydalaning.",
            reply_markup=create_main_keyboard()
        )


@dp.callback_query(lambda c: c.data and c.data.startswith('quick_convert_'))
async def process_quick_convert(callback: types.CallbackQuery):
    """Process quick conversion from inline button"""
    try:
        parts = callback.data.replace('quick_convert_', '').split('_')
        amount = float(parts[0])
        from_currency = parts[1]
        to_currency = parts[2]
        
        rates = await currency_api.get_rates()
        if not rates:
            await callback.answer("❌ Kurslarni olishda xatolik yuz berdi.", show_alert=True)
            return
        
        result = currency_api.convert(amount, from_currency, to_currency, rates)
        
        if result is None:
            await callback.answer("❌ Konvertatsiya qilishda xatolik.", show_alert=True)
            return
        
        # Calculate the exchange rate
        exchange_rate = result / amount if amount > 0 else 0
        
        # Save to history
        db.add_conversion_history(
            callback.from_user.id, amount, from_currency, to_currency, result, exchange_rate
        )
        
        pair_str = f"{from_currency}/{to_currency}"
        result_text = (
            f"💱 {amount:,.2f} {from_currency} = {result:,.2f} {to_currency}\n\n"
            f"Kurs: 1 {from_currency} = {exchange_rate:,.2f} {to_currency}"
        )
        
        keyboard = create_conversion_result_keyboard(from_currency, to_currency, pair_str)
        
        await callback.message.edit_text(result_text + get_affiliate_footer(), reply_markup=keyboard)
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in quick convert: {e}")
        await callback.answer("❌ Xatolik yuz berdi.", show_alert=True)


@dp.callback_query(lambda c: c.data == 'refresh_rates')
async def handle_refresh_rates(callback: types.CallbackQuery):
    """Refresh exchange rates"""
    await cmd_rates(callback.message)
    await callback.answer("✅ Kurslar yangilandi!")


@dp.callback_query(lambda c: c.data == 'convert_from_rates')
async def handle_convert_from_rates(callback: types.CallbackQuery, state: FSMContext):
    """Start conversion from rates"""
    favorites = db.get_favorites(callback.from_user.id)
    keyboard = create_currency_keyboard(favorites)
    
    await callback.message.answer(
        "💱 Valyuta konvertatsiyasi\n\n"
        "Miqdorni kiriting yoki juftlikni tanlang:",
        reply_markup=keyboard
    )
    await state.set_state(ConversionStates.waiting_for_amount)
    await callback.answer()


@dp.callback_query(lambda c: c.data == 'new_alert')
async def handle_new_alert(callback: types.CallbackQuery, state: FSMContext):
    """Start new alert setup"""
    message = types.Message(
        message_id=callback.message.message_id,
        date=callback.message.date,
        chat=callback.message.chat,
        from_user=callback.from_user,
        content_type='text'
    )
    message.text = "/alert"
    message.answer = callback.message.answer
    await cmd_alert(message, state)
    await callback.answer()


@dp.callback_query(lambda c: c.data == 'add_favorite')
async def handle_add_favorite_menu(callback: types.CallbackQuery):
    """Show add favorite menu"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="USD/UZS", callback_data="add_fav_USD/UZS"),
            InlineKeyboardButton(text="EUR/UZS", callback_data="add_fav_EUR/UZS"),
        ],
        [
            InlineKeyboardButton(text="RUB/UZS", callback_data="add_fav_RUB/UZS"),
            InlineKeyboardButton(text="KZT/UZS", callback_data="add_fav_KZT/UZS"),
        ],
        [
            InlineKeyboardButton(text="UZS/USD", callback_data="add_fav_UZS/USD"),
            InlineKeyboardButton(text="UZS/EUR", callback_data="add_fav_UZS/EUR"),
        ],
    ])
    await callback.message.edit_text("Qaysi juftlikni qo'shmoqchisiz?", reply_markup=keyboard)
    await callback.answer()


@dp.callback_query(lambda c: c.data == 'back_to_main')
async def handle_back_to_main(callback: types.CallbackQuery):
    """Return to main menu"""
    await callback.answer("🏠 Asosiy menyuga qaytdingiz")


@dp.callback_query(lambda c: c.data == 'convert_again')
async def handle_convert_again(callback: types.CallbackQuery, state: FSMContext):
    """Start conversion again"""
    favorites = db.get_favorites(callback.from_user.id)
    await callback.message.edit_text(
        "💱 Valyuta konvertatsiyasi\n\n"
        "Miqdorni kiriting yoki juftlikni tanlang:",
        reply_markup=create_currency_keyboard(favorites)
    )
    await state.set_state(ConversionStates.waiting_for_amount)
    await callback.answer()


@dp.callback_query(lambda c: c.data == 'show_all_rates')
async def handle_show_all_rates(callback: types.CallbackQuery):
    """Show all rates"""
    message = types.Message(
        message_id=callback.message.message_id,
        date=callback.message.date,
        chat=callback.message.chat,
        from_user=callback.from_user,
        content_type='text'
    )
    message.text = "/rates"
    message.answer = callback.message.answer
    await cmd_rates(message)
    await callback.answer()


@dp.callback_query(lambda c: c.data and c.data.startswith('toggle_fav_'))
async def handle_toggle_favorite(callback: types.CallbackQuery):
    """Toggle favorite"""
    pair = callback.data.replace('toggle_fav_', '')
    is_fav = db.is_favorite(callback.from_user.id, pair)
    
    if is_fav:
        db.remove_favorite(callback.from_user.id, pair)
        await callback.answer("✅ Sevimlilardan olib tashlandi!", show_alert=True)
    else:
        db.add_favorite(callback.from_user.id, pair)
        await callback.answer("✅ Sevimlilariga qo'shildi!", show_alert=True)


@dp.callback_query(lambda c: c.data == 'share_conversion')
async def handle_share_conversion(callback: types.CallbackQuery):
    """Share conversion result"""
    await callback.answer("📤 Natijani boshqa botlar orqali ulashishingiz mumkin!", show_alert=True)


# Background Tasks
async def check_alerts():
    """Background task to check and trigger alerts"""
    while True:
        try:
            await asyncio.sleep(300)  # Check every 5 minutes
            
            # Get all active alerts
            alerts = db.get_all_alerts()
            if not alerts:
                continue
            
            # Get current rates
            rates = await currency_api.get_rates()
            if not rates:
                continue
            
            # Check each alert
            for alert in alerts:
                pair = alert['currency_pair']
                threshold = alert['threshold']
                direction = alert['direction']
                user_id = alert['user_id']
                
                # Get current rate for the pair
                from_curr, to_curr = CURRENCY_PAIRS.get(pair, (None, None))
                if not from_curr or not to_curr:
                    continue
                
                current_rate = currency_api.convert(1, from_curr, to_curr, rates)
                if current_rate is None:
                    continue
                
                # Check if alert should trigger
                should_trigger = False
                if direction == 'UP' and current_rate >= threshold:
                    should_trigger = True
                elif direction == 'DOWN' and current_rate <= threshold:
                    should_trigger = True
                
                if should_trigger:
                    direction_text = "yuqoriga chiqdi" if direction == 'UP' else "pastga tushdi"
                    message_text = (
                        f"🚨 Ogohlantirish!\n\n"
                        f"{pair} kursi {direction_text} va {current_rate:,.2f} ga yetdi!\n"
                        f"Siz sozlagan chegara: {threshold:,.2f}"
                    )
                    
                    try:
                        await bot.send_message(user_id, message_text + get_affiliate_footer())
                        # Remove alert after triggering
                        db.remove_alert(alert['id'])
                    except TelegramAPIError as e:
                        logger.error(f"Error sending alert to user {user_id}: {e}")
                        # Remove alert if user blocked the bot
                        if "chat not found" in str(e).lower() or "blocked" in str(e).lower():
                            db.remove_alert(alert['id'])
                        
        except Exception as e:
            logger.error(f"Error in check_alerts: {e}")


async def send_daily_reports():
    """Background task to send daily rate reports"""
    # Tashkent timezone (UTC+5)
    target_time = time(10, 0)  # 10:00 AM
    
    while True:
        try:
            now = datetime.now()
            current_time = now.time()
            
            # Calculate seconds until target time
            current_seconds = current_time.hour * 3600 + current_time.minute * 60 + current_time.second
            target_seconds = target_time.hour * 3600 + target_time.minute * 60
            
            if current_time < target_time:
                # Wait until target time today
                wait_seconds = target_seconds - current_seconds
            else:
                # Wait until target time tomorrow
                wait_seconds = (24 * 3600) - current_seconds + target_seconds
            
            await asyncio.sleep(wait_seconds)
            
            # Get subscribed users
            subscribers = db.get_subscribers()
            if not subscribers:
                continue
            
            # Get current rates
            rates = await currency_api.get_rates()
            if not rates:
                continue
            
            # Prepare report message
            report_text = (
                "📊 Kunlik valyuta kurslari hisoboti\n\n"
                f"🇺🇸 USD/UZS: {rates.get('USD', 'N/A'):,.2f}\n"
                f"🇪🇺 EUR/UZS: {rates.get('EUR', 'N/A'):,.2f}\n"
                f"🇷🇺 RUB/UZS: {rates.get('RUB', 'N/A'):,.2f}\n"
                f"🇰🇿 KZT/UZS: {rates.get('KZT', 'N/A'):,.2f}\n"
                f"\n📅 {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            )
            
            # Send to all subscribers
            for user_id in subscribers:
                try:
                    await bot.send_message(user_id, report_text + get_affiliate_footer())
                except TelegramAPIError as e:
                    logger.error(f"Error sending daily report to user {user_id}: {e}")
                    # Unsubscribe if user blocked the bot
                    if "chat not found" in str(e).lower() or "blocked" in str(e).lower():
                        db.unsubscribe_user(user_id)
                        
        except Exception as e:
            logger.error(f"Error in send_daily_reports: {e}")
            await asyncio.sleep(3600)  # Wait 1 hour on error


async def on_startup():
    """Initialize on bot startup"""
    logger.info("Bot is starting...")
    
    # Initialize database
    db.init_db()
    logger.info("Database initialized")
    
    # Start background tasks
    asyncio.create_task(check_alerts())
    asyncio.create_task(send_daily_reports())
    logger.info("Background tasks started")


async def on_shutdown():
    """Cleanup on bot shutdown"""
    logger.info("Bot is shutting down...")
    await bot.session.close()


async def main():
    """Main function to run the bot"""
    # Check if BOT_TOKEN is set
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN environment variable is not set!")
        return
    
    # Register startup and shutdown handlers
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    # Start the bot
    await dp.start_polling(bot, skip_updates=True)


if __name__ == '__main__':
    asyncio.run(main())
