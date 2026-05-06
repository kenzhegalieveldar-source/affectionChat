import logging
import sqlite3
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ContextTypes, ConversationHandler, filters
)

BOT_TOKEN = "8532310274:AAGENQkq0wFOfClhuzg0JdRcEJwq6YZOA7o"
GROUP_LINK = "https://t.me/+zxfPd9YP9EowZTBi"

ASK_NAME, ASK_AGE, ASK_CITY = range(3)

logging.basicConfig(level=logging.INFO)

# --- БАЗА ---
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        name TEXT,
        age INTEGER,
        city TEXT,
        joined_date TEXT
    )''')
    conn.commit()
    conn.close()

# --- СТАРТ ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привет!\n\n"
        "Чтобы попасть в чат, нужно пройти небольшую регистрацию.\n\n"
        "Как тебя зовут?"
    )
    return ASK_NAME

# --- ИМЯ ---
async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['name'] = update.message.text.strip()
    await update.message.reply_text("Сколько тебе лет? (цифрами)")
    return ASK_AGE

# --- ВОЗРАСТ ---
async def get_age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data['age'] = int(update.message.text)
        await update.message.reply_text("Из какого ты города?")
        return ASK_CITY
    except:
        await update.message.reply_text("Напиши возраст цифрами.")
        return ASK_AGE

# --- ГОРОД + ФИНАЛ ---
async def get_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['city'] = update.message.text.strip()
    user = update.effective_user

    # сохраняем
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''INSERT OR REPLACE INTO users 
        (user_id, name, age, city, joined_date)
        VALUES (?, ?, ?, ?, ?)''',
        (user.id,
         context.user_data['name'],
         context.user_data['age'],
         context.user_data['city'],
         datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

    # кнопка
    keyboard = [[InlineKeyboardButton("🚀 Войти в чат", url=GROUP_LINK)]]

    await update.message.reply_text(
        "✅ Регистрация завершена!\n\n"
        "Теперь можешь зайти в чат:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    return ConversationHandler.END

# --- ОТМЕНА ---
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Регистрация отменена.")
    return ConversationHandler.END

# --- MAIN ---
def main():
    init_db()

    app = Application.builder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            ASK_AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_age)],
            ASK_CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_city)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv)

    print("🚀 Бот запущен")
    app.run_polling()

if __name__ == '__main__':
    main()