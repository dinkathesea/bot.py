import os
import time
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ── змінні з оточення (Railway → Variables) ─────────────────────────────────────
API_TOKEN = os.getenv("BOT_TOKEN")                       # обов'язково
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "0"))     # 318752994
CHANNEL_LINK = os.getenv("CHANNEL_LINK", "")
WAYFORPAY_URL = os.getenv("WAYFORPAY_URL", "")

if not API_TOKEN:
    raise ValueError("BOT_TOKEN is not set. Add it in Railway → Variables.")

bot = telebot.TeleBot(API_TOKEN)
user_language = {}
waiting_for_email = set()

# ── /start ─────────────────────────────────────────────────────────────────────
@bot.message_handler(commands=['start'])
def send_welcome(message):
    chat_id = message.chat.id
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("Українська 🇺🇦", callback_data='lang_ua'),
        InlineKeyboardButton("English 🇬🇧", callback_data='lang_en')
    )

    bot.send_chat_action(chat_id, 'typing')
    time.sleep(0.5)

    bot.send_message(
        chat_id,
        "Hi, cutie! Thank you for being so supportive! 🫂 Please choose your language 👇🏻",
        reply_markup=markup
    )

# ── вибір мови ─────────────────────────────────────────────────────────────────
@bot.callback_query_handler(func=lambda call: call.data.startswith('lang_'))
def handle_language_selection(call):
    chat_id = call.message.chat.id
    lang = call.data.split('_')[1]
    user_language[chat_id] = lang

    if lang == 'ua':
        text = (
            "Смаколику, вітаю! 🍓\n"
            "Ти на порозі вступу до закритого каналу, де пристрасть виражають через їжу, "
            "поклоняються дивним смаковим поєднанням і не бояться додати трошки (чи не трошки) перчику 😈\n\n"
            "Доступ коштує 300 грн/міс.\n"
            "Щомісяця 20% з підписок я надсилаю на перевірені збори і ділюсь звітами у каналі."
        )
        pay_button = InlineKeyboardMarkup()
        pay_button.add(InlineKeyboardButton("📄 Оформити підписку", url=WAYFORPAY_URL))

        bot.send_chat_action(chat_id, 'typing')
        time.sleep(3)
        bot.send_message(chat_id, text, reply_markup=pay_button)

        confirm_button = InlineKeyboardMarkup()
        confirm_button.add(InlineKeyboardButton("✅ Я оплатив(ла) / I’ve paid", callback_data='confirm_payment'))

        bot.send_chat_action(chat_id, 'typing')
        time.sleep(3)
        bot.send_message(chat_id, "Після оплати тицни кнопку нижче:", reply_markup=confirm_button)

    elif lang == 'en':
        text = (
            "Hey you tasty babe! 🍓\n"
            "You're about to enter a private space where passion is served on a plate, we worship weird flavor pairings "
            "and never shy away from adding a little (or a lot of) spice 🌶 to the everyday. 😈\n\n"
            "Subscription is 300 UAH/month.\n"
            "Every month, 20% is donated to verified causes, and I post transparent reports in the channel."
        )
        pay_button = InlineKeyboardMarkup()
        pay_button.add(InlineKeyboardButton("📄 Subscribe", url=WAYFORPAY_URL))

        bot.send_chat_action(chat_id, 'typing')
        time.sleep(3)
        bot.send_message(chat_id, text, reply_markup=pay_button)

        confirm_button = InlineKeyboardMarkup()
        confirm_button.add(InlineKeyboardButton("✅ I’ve paid / Я оплатив(ла)", callback_data='confirm_payment'))

        bot.send_chat_action(chat_id, 'typing')
        time.sleep(3)
        bot.send_message(chat_id, "After payment, click the button below:", reply_markup=confirm_button)

# ── підтвердження оплати → запит email ────────────────────────────────────────
@bot.callback_query_handler(func=lambda call: call.data == 'confirm_payment')
def ask_email(call):
    chat_id = call.message.chat.id
    lang = user_language.get(chat_id, 'ua')

    waiting_for_email.add(chat_id)

    bot.send_chat_action(chat_id, 'typing')
    time.sleep(1.5)

    if lang == 'ua':
        bot.send_message(chat_id, "Вкажи, будь ласка, email, з якого ти здійснював(ла) оплату:")
    else:
        bot.send_message(chat_id, "Please enter the email address you used for the payment:")

# ── обробка email ─────────────────────────────────────────────────────────────
@bot.message_handler(func=lambda message: message.chat.id in waiting_for_email)
def handle_email(message):
    chat_id = message.chat.id
    email = message.text
    username = message.from_user.username or "No username"
    lang = user_language.get(chat_id, 'ua')

    waiting_for_email.remove(chat_id)

    # Повідомлення адміну
    bot.send_chat_action(chat_id, 'typing')
    time.sleep(1.5)

    if ADMIN_CHAT_ID:
        if lang == 'ua':
            admin_msg = f"🔔 Дякую, тебе зареєстровано!\n\nEmail: {email}\nUsername: @{username}"
        else:
            admin_msg = f"🔔 Thank you, you’re registered!\n\nEmail: {email}\nUsername: @{username}"
        bot.send_message(ADMIN_CHAT_ID, admin_msg)

    # Посилання на канал користувачу
    bot.send_chat_action(chat_id, 'typing')
    time.sleep(1.5)

    if lang == 'ua':
        bot.send_message(
            chat_id,
            f"Вітаю в закритому клубі! 🎉\nОсь лінк на канал, bon appetit 🫦: {CHANNEL_LINK}"
        )
    else:
        bot.send_message(
            chat_id,
            f"Welcome to the private club! 🎉\nHere is the channel link, bon appetit 🫦: {CHANNEL_LINK}"
        )

    # GIF
    bot.send_chat_action(chat_id, 'upload_photo')
    time.sleep(1.2)
    bot.send_animation(
        chat_id=chat_id,
        animation="https://media1.giphy.com/media/v1.Y2lkPTc5MGI3NjExc293cnNpMGJja290MG81NHRneWdiZjByYXc5YXMzeWJybzF0eTdkdSZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/9dTzXZY6qncBO/giphy.gif"
    )

# ── /language ─────────────────────────────────────────────────────────────────
@bot.message_handler(commands=['language'])
def change_language(message):
    chat_id = message.chat.id
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("Українська 🇺🇦", callback_data='lang_ua'),
        InlineKeyboardButton("English 🇬🇧", callback_data='lang_en')
    )
    bot.send_message(chat_id, "Choose your language / Обери мову:", reply_markup=markup)

# ── /plans ────────────────────────────────────────────────────────────────────
@bot.message_handler(commands=['plans'])
def show_plans(message):
    chat_id = message.chat.id
    lang = user_language.get(chat_id, 'ua')

    if lang == 'ua':
        text = (
            "Доступ коштує 300 грн/міс.\n"
            "Щомісяця 20% з підписок я надсилаю на перевірені збори і ділюсь звітами у каналі."
        )
        button = InlineKeyboardMarkup()
        button.add(InlineKeyboardButton("📄 Оформити підписку", url=WAYFORPAY_URL))
        bot.send_message(chat_id, text, reply_markup=button)
    else:
        text = (
            "Subscription is 300 UAH/month.\n"
            "Every month, 20% is donated to verified causes, and I post transparent reports in the channel."
        )
        button = InlineKeyboardMarkup()
        button.add(InlineKeyboardButton("📄 Subscribe", url=WAYFORPAY_URL))
        bot.send_message(chat_id, text, reply_markup=button)

# ── /cancel ───────────────────────────────────────────────────────────────────
@bot.message_handler(commands=['cancel'])
def cancel_subscription(message):
    chat_id = message.chat.id
    lang = user_language.get(chat_id, 'ua')

    if lang == 'ua':
        text = ("Щоб скасувати підписку, відкрий свою електронну пошту, знайди лист від WayforPay з підтвердженням підписки "
                "та натисни кнопку *«Скасувати підписку»* або напиши мені, і я допоможу вручну 💌")
    else:
        text = ("To cancel your subscription, open your email inbox, find the WayforPay confirmation email and click the "
                "*'Cancel subscription'* button — or text me directly and I’ll help 💌")

    bot.send_message(chat_id, text, parse_mode='Markdown')

# ── /ping ────────────────────────────────────────────────────────────────────
@bot.message_handler(commands=['ping'])
def ping(message):
    bot.send_message(message.chat.id, "pong 🏓")
    print("💬 Ping received and replied")

# ── запуск long polling ───────────────────────────────────────────────────────
if __name__ == "__main__":
    bot.set_my_commands([
        telebot.types.BotCommand("start", "Start the bot"),
        telebot.types.BotCommand("language", "Change language"),
        telebot.types.BotCommand("plans", "View subscription plans"),
        telebot.types.BotCommand("cancel", "Cancel subscription"),
        telebot.types.BotCommand("ping", "Health check")
    ])
    bot.infinity_polling()
