import asyncio
import logging
import sqlite3
import os
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, LabeledPrice
from aiogram.filters import Command
from aiogram import F

# НАСТРОЙКИ
BOT_TOKEN = "8336377583:AAFiSax6rax_FABQgW0E3Vyma-GAyE3VLzM"
PRICE_IN_STARS = 60
VPN_KEY = "ssconf://fastvanya.com/vanya/ff8f58a1-7a2d-400d-8c6d-b73a3a52d4f8"

def init_db():
    conn = sqlite3.connect('vpn_bot.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id INTEGER PRIMARY KEY, username TEXT, first_name TEXT, joined_date TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS paid_users
                 (user_id INTEGER PRIMARY KEY, payment_id TEXT, stars_amount INTEGER, payment_date TIMESTAMP)''')
    conn.commit()
    conn.close()

def is_user_paid(user_id):
    conn = sqlite3.connect('vpn_bot.db')
    c = conn.cursor()
    c.execute("SELECT user_id FROM paid_users WHERE user_id = ?", (user_id,))
    result = c.fetchone()
    conn.close()
    return result is not None

def mark_user_as_paid(user_id, payment_id, stars_amount):
    conn = sqlite3.connect('vpn_bot.db')
    c = conn.cursor()
    c.execute("INSERT INTO paid_users (user_id, payment_id, stars_amount, payment_date) VALUES (?, ?, ?, ?)",
              (user_id, payment_id, stars_amount, datetime.now()))
    conn.commit()
    conn.close()

def register_user(user_id, username, first_name):
    conn = sqlite3.connect('vpn_bot.db')
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users (user_id, username, first_name, joined_date) VALUES (?, ?, ?, ?)",
              (user_id, username, first_name, datetime.now()))
    conn.commit()
    conn.close()

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def get_main_menu(user_id):
    if is_user_paid(user_id):
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔑 МОЙ КЛЮЧ", callback_data="get_key"),
             InlineKeyboardButton(text="📖 ИНСТРУКЦИЯ", callback_data="instruction")],
            [InlineKeyboardButton(text="📱 ПРИЛОЖЕНИЯ", callback_data="apps"),
             InlineKeyboardButton(text="💡 СОВЕТЫ", callback_data="tips")],
            [InlineKeyboardButton(text="📞 ПОДДЕРЖКА", callback_data="support"),
             InlineKeyboardButton(text="⭐️ ОТЗЫВ", callback_data="review")]
        ])
    else:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"💰 КУПИТЬ VPN ЗА {PRICE_IN_STARS} ⭐️", callback_data="pay")],
            [InlineKeyboardButton(text="ℹ️ О СЕРВИСЕ", callback_data="about"),
             InlineKeyboardButton(text="📱 ПРИЛОЖЕНИЯ", callback_data="apps")],
            [InlineKeyboardButton(text="❓ FAQ", callback_data="faq"),
             InlineKeyboardButton(text="📞 ПОДДЕРЖКА", callback_data="support")]
        ])
    return keyboard

@dp.message(Command("start"))
async def start(message: types.Message):
    user = message.from_user
    register_user(user.id, user.username, user.first_name)
    
    welcome_text = f"""╔═══ ✨ Добро пожаловать ✨ ═══╗

👋 Привет, {user.first_name}!

⚡️ **VPN ДЯДЯ ВАНЯ** - быстро и надежно
💰 Цена: {PRICE_IN_STARS} ⭐️ (навсегда)

👇 Выберите действие:
╚══════════════════════╝"""
    
    await message.answer(welcome_text, reply_markup=get_main_menu(user.id), parse_mode='Markdown')

@dp.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "╔═══ ✨ Главное меню ✨ ═══╗\n\n👇 Выберите действие:\n╚══════════════════════╝",
        reply_markup=get_main_menu(callback.from_user.id),
        parse_mode='Markdown'
    )

@dp.callback_query(F.data == "pay")
async def pay_callback(callback: types.CallbackQuery):
    await callback.answer()
    prices = [LabeledPrice(label='VPN "Дядя Ваня"', amount=PRICE_IN_STARS)]
    await callback.message.answer_invoice(
        title='VPN "Дядя Ваня"',
        description='✅ Бессрочный доступ',
        currency='XTR',
        prices=prices,
        start_parameter='vpn',
        payload='vpn-payment'
    )

@dp.callback_query(F.data == "get_key")
async def get_key_callback(callback: types.CallbackQuery):
    await callback.answer()
    if is_user_paid(callback.from_user.id):
        await callback.message.edit_text(
            f"╔═══ 🔑 Ваш ключ ═══╗\n\n`{VPN_KEY}`\n\n╚════════════════╝",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="◀️ В меню", callback_data="back_to_menu")]
            ]),
            parse_mode='Markdown'
        )
    else:
        await callback.message.edit_text("❌ У вас нет доступа", reply_markup=get_main_menu(callback.from_user.id))

@dp.callback_query(F.data == "instruction")
async def instruction_callback(callback: types.CallbackQuery):
    await callback.answer()
    text = """╔═══ 📖 Инструкция ═══╗

📱 **iOS:** Shadowrocket
🤖 **Android:** v2rayNG
💻 **Windows:** Hiddify

1. Скачайте приложение
2. Вставьте ключ
3. Подключитесь
╚══════════════════╝"""
    await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ В меню", callback_data="back_to_menu")]
    ]), parse_mode='Markdown')

@dp.callback_query(F.data == "apps")
async def apps_callback(callback: types.CallbackQuery):
    await callback.answer()
    text = """╔═══ 📱 Приложения ═══╗

🍎 **iOS:** Shadowrocket, Streisand
🤖 **Android:** v2rayNG, Hiddify
💻 **Windows/Mac:** Hiddify, v2rayN
╚══════════════════╝"""
    await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ В меню", callback_data="back_to_menu")]
    ]), parse_mode='Markdown')

@dp.callback_query(F.data == "about")
async def about_callback(callback: types.CallbackQuery):
    await callback.answer()
    text = f"""╔═══ ℹ️ О сервисе ═══╗

🚀 VPN Дядя Ваня
💰 Цена: {PRICE_IN_STARS} ⭐️
⏱ Срок: НАВСЕГДА
🌍 Серверы: Россия
╚══════════════════╝"""
    await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ В меню", callback_data="back_to_menu")]
    ]), parse_mode='Markdown')

@dp.callback_query(F.data == "faq")
async def faq_callback(callback: types.CallbackQuery):
    await callback.answer()
    text = """╔═══ ❓ FAQ ═══╗

❔ Как купить звезды? → Настройки → My Stars
❔ Сколько действует? → Навсегда
❔ Не работает? → Напишите в поддержку
╚══════════════╝"""
    await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ В меню", callback_data="back_to_menu")]
    ]), parse_mode='Markdown')

@dp.callback_query(F.data == "support")
async def support_callback(callback: types.CallbackQuery):
    await callback.answer()
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📞 Написать", url="https://t.me/fastvanya_support")],
        [InlineKeyboardButton(text="◀️ В меню", callback_data="back_to_menu")]
    ])
    await callback.message.edit_text(
        "╔═══ 📞 Поддержка ═══╗\n\nНапишите нам, поможем!\n╚════════════════╝",
        reply_markup=keyboard,
        parse_mode='Markdown'
    )

@dp.pre_checkout_query()
async def pre_checkout_query(pre_checkout_q: types.PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_q.id, ok=True)

@dp.message(F.successful_payment)
async def successful_payment(message: types.Message):
    payment = message.successful_payment
    user_id = message.from_user.id
    mark_user_as_paid(user_id, payment.telegram_payment_charge_id, payment.total_amount)
    
    await message.answer(
        f"╔═══ ✅ Оплата успешна ═══╗\n\n🔑 Ключ:\n`{VPN_KEY}`\n\n╚══════════════════╝",
        parse_mode='Markdown'
    )
    print(f"💰 Оплата: {user_id}")

async def main():
    init_db()
    print("✅ Бот запущен!")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
