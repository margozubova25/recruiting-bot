import logging
import os
from datetime import datetime
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)

# === БЕЗОПАСНО: токен и ID берутся из переменных окружения ===
BOT_TOKEN = os.environ["BOT_TOKEN"]
HR_CHAT_ID = int(os.environ["HR_CHAT_ID"])

# Состояния диалога
FULL_NAME, BIRTH_DATE, POSITION, EDUCATION, EXPERIENCE, PERSONAL_QUALITIES = range(6)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌟 Добрый день! Вас приветствует бот косметологической клиники *Insomnia*.\n\n"
        "Мы рады, что вы интересуетесь работой у нас! 💆‍♀️\n"
        "Пожалуйста, ответьте на несколько вопросов для подачи заявки.\n\n"
        "*Чтобы отменить — введите /cancel.*\n\n"
        "👉 Введите, пожалуйста, ваше *ФИО*:",
        parse_mode="Markdown"
    )
    return FULL_NAME

# ФИО
async def full_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["full_name"] = update.message.text
    await update.message.reply_text("📅 Укажите вашу *дату рождения* (например: 15.03.1990):", parse_mode="Markdown")
    return BIRTH_DATE

# Дата рождения
async def birth_date(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["birth_date"] = update.message.text
    await update.message.reply_text(
        "💼 На какую *должность* вы претендуете? (например: косметолог, администратор, массажист и т.д.)",
        parse_mode="Markdown"
    )
    return POSITION

# Должность
async def position(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["position"] = update.message.text
    await update.message.reply_text(
        "🎓 Расскажите об вашем *образовании* (где учились, специальность, год окончания):",
        parse_mode="Markdown"
    )
    return EDUCATION

# Образование
async def education(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["education"] = update.message.text
    await update.message.reply_text(
        "💼 Опишите ваш *опыт работы* в сфере красоты и здоровья:",
        parse_mode="Markdown"
    )
    return EXPERIENCE

# Опыт работы
async def experience(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["experience"] = update.message.text
    await update.message.reply_text(
        "✨ Какие *личные качества* помогают вам в работе? (например: внимательность, коммуникабельность):",
        parse_mode="Markdown"
    )
    return PERSONAL_QUALITIES

# Личные качества → отправка HR
async def personal_qualities(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["personal_qualities"] = update.message.text
    context.user_data["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M")

    user = update.message.from_user
    contact = f"@{user.username}" if user.username else f"ID: {user.id}"

    hr_message = (
        f"📩 *Новая заявка на работу в Insomnia!*\n\n"
        f"👤 *ФИО:* {context.user_data['full_name']}\n"
        f"📅 *Дата рождения:* {context.user_data['birth_date']}\n"
        f"💼 *Должность:* {context.user_data['position']}\n"
        f"🎓 *Образование:* {context.user_data['education']}\n"
        f"💼 *Опыт:* {context.user_data['experience']}\n"
        f"✨ *Качества:* {context.user_data['personal_qualities']}\n\n"
        f"Telegram: {contact}"
    )

    try:
        await context.bot.send_message(chat_id=HR_CHAT_ID, text=hr_message, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"Не удалось отправить HR: {e}")

    # Подтверждение кандидату
    await update.message.reply_text(
        "✅ Спасибо за вашу заявку!\n\n"
        "Наш HR-менеджер внимательно изучит вашу анкету и свяжется с вами в ближайшее время.\n\n"
        "С любовью, команда клиники *Insomnia* 💆‍♀️✨",
        parse_mode="Markdown"
    )
    return ConversationHandler.END

# Отмена
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❌ Подача заявки отменена.\n\n"
        "Если захотите начать снова — просто введите /start."
    )
    return ConversationHandler.END

# Основная функция
def main():
    application = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            FULL_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, full_name)],
            BIRTH_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, birth_date)],
            POSITION: [MessageHandler(filters.TEXT & ~filters.COMMAND, position)],
            EDUCATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, education)],
            EXPERIENCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, experience)],
            PERSONAL_QUALITIES: [MessageHandler(filters.TEXT & ~filters.COMMAND, personal_qualities)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    application.add_handler(conv_handler)
    application.run_polling()

if __name__ == "__main__":
    print("✅ Бот запущен! Напишите ему в Telegram.")
    main()