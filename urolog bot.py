import os
import json
import logging
from datetime import datetime
from telebot import TeleBot, types

TOKEN = "8699641669:AAFrwCQvfCCvHZSdOkZclcrCe1-9e7v794o"
ADMIN_ID = 748753861

bot = TeleBot(TOKEN)

# User state storage
user_states = {}
# { user_id: { "step": "name"|"phone"|"age"|"message", "data": {...} } }

WELCOME_TEXT = """👨‍⚕️ *Dr. Jasur Mirzayev*
_Urologiya bo'yicha oliy toifali mutaxassis_

🏥 «Salomatlik» tibbiyot markazi
📍 Toshkent, Chilonzor tumani, 3-mavze, 12-uy
🕐 Dush–Juma: 9:00–18:00 | Shanba: 9:00–14:00

💰 *Narxlar:*
• Klinikada konsultatsiya: *150 000 so'm*
• Online konsultatsiya: *100 000 so'm*

Quyidan kerakli bo'limni tanlang 👇"""

INFO_TEXT = """📋 *Shifokor haqida*

Men urologiya sohasida 15 yildan ortiq faoliyat olib boraman.

🩺 *Ixtisoslashuv:*
• Buyrak va siydik yo'llari kasalliklari
• Prostata adenomasi va prostatit
• Erkaklar bepushtligi
• Siydik yo'llari infektsiyalari
• Buyrak toshlari (urolitiaz)
• Qovuq kasalliklari

🎓 Toshkent tibbiyot akademiyasi, Urologiya bo'limi"""

def main_menu():
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("📋 Qabulga yozilish", callback_data="apply"),
        types.InlineKeyboardButton("👨‍⚕️ Shifokor haqida", callback_data="info"),
        types.InlineKeyboardButton("💰 Narxlar", callback_data="prices"),
        types.InlineKeyboardButton("📞 Bog'lanish", callback_data="contact"),
    )
    return markup

def back_menu():
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Orqaga", callback_data="back"))
    return markup

@bot.message_handler(commands=["start"])
def start(message):
    user_states.pop(message.from_user.id, None)
    bot.send_message(
        message.chat.id,
        WELCOME_TEXT,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )

@bot.callback_query_handler(func=lambda c: c.data == "back")
def go_back(call):
    user_states.pop(call.from_user.id, None)
    bot.edit_message_text(
        WELCOME_TEXT,
        call.message.chat.id,
        call.message.message_id,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )

@bot.callback_query_handler(func=lambda c: c.data == "info")
def show_info(call):
    bot.edit_message_text(
        INFO_TEXT,
        call.message.chat.id,
        call.message.message_id,
        parse_mode="Markdown",
        reply_markup=back_menu()
    )

@bot.callback_query_handler(func=lambda c: c.data == "prices")
def show_prices(call):
    text = (
        "💰 *Konsultatsiya narxlari*\n\n"
        "🏥 Klinikada: *150 000 so'm*\n"
        "💻 Online: *100 000 so'm*\n\n"
        "Qabulga yozilish uchun tugmani bosing 👇"
    )
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("📋 Qabulga yozilish", callback_data="apply"),
        types.InlineKeyboardButton("🔙 Orqaga", callback_data="back"),
    )
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                          parse_mode="Markdown", reply_markup=markup)

@bot.callback_query_handler(func=lambda c: c.data == "contact")
def show_contact(call):
    text = (
        "📞 *Bog'lanish*\n\n"
        "📱 Tel: +998 90 123 45 67\n"
        "📍 Toshkent, Chilonzor tumani, 3-mavze, 12-uy\n"
        "🕐 Dush–Juma: 9:00–18:00\n"
        "🕐 Shanba: 9:00–14:00"
    )
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                          parse_mode="Markdown", reply_markup=back_menu())

@bot.callback_query_handler(func=lambda c: c.data == "apply")
def start_apply(call):
    user_states[call.from_user.id] = {"step": "name", "data": {}}
    bot.edit_message_text(
        "📋 *Qabulga yozilish*\n\n👤 Ismingizni kiriting:",
        call.message.chat.id,
        call.message.message_id,
        parse_mode="Markdown"
    )

@bot.message_handler(func=lambda m: m.from_user.id in user_states)
def handle_steps(message):
    uid = message.from_user.id
    state = user_states.get(uid)
    if not state:
        return

    step = state["step"]
    text = message.text.strip()

    if step == "name":
        state["data"]["name"] = text
        state["step"] = "phone"
        bot.send_message(message.chat.id, "📞 Telefon raqamingizni kiriting:\n_(+998 90 000 00 00)_", parse_mode="Markdown")

    elif step == "phone":
        state["data"]["phone"] = text
        state["step"] = "age"
        bot.send_message(message.chat.id, "🎂 Yoshingizni kiriting:\n_(Masalan: 35)_", parse_mode="Markdown")

    elif step == "age":
        state["data"]["age"] = text
        state["step"] = "problem"
        bot.send_message(message.chat.id, "💬 Muammo yoki savolingizni qisqacha yozing:", parse_mode="Markdown")

    elif step == "problem":
        state["data"]["problem"] = text
        data = state["data"]
        user_states.pop(uid, None)

        # Confirm to user
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🏠 Bosh menyu", callback_data="back"))
        bot.send_message(
            message.chat.id,
            "✅ *Arizangiz qabul qilindi!*\n\nTez orada shifokor siz bilan bog'lanadi. 🙏",
            parse_mode="Markdown",
            reply_markup=markup
        )

        # Notify admin
        now = datetime.now().strftime("%d.%m.%Y %H:%M")
        tg_user = f"@{message.from_user.username}" if message.from_user.username else "yo'q"
        admin_text = (
            f"🔔 *Yangi ariza!*\n"
            f"━━━━━━━━━━━━━━━\n"
            f"👤 Ism: *{data['name']}*\n"
            f"📞 Telefon: *{data['phone']}*\n"
            f"🎂 Yosh: *{data['age']}*\n"
            f"💬 Muammo: _{data['problem']}_\n"
            f"━━━━━━━━━━━━━━━\n"
            f"📱 Telegram: {tg_user}\n"
            f"🕐 Vaqt: {now}"
        )
        markup_admin = types.InlineKeyboardMarkup()
        markup_admin.add(
            types.InlineKeyboardButton(
                "📞 Bog'lanish",
                url=f"https://t.me/{message.from_user.username}" if message.from_user.username else f"tg://user?id={uid}"
            )
        )
        bot.send_message(ADMIN_ID, admin_text, parse_mode="Markdown", reply_markup=markup_admin)

@bot.message_handler(func=lambda m: True)
def fallback(message):
    user_states.pop(message.from_user.id, None)
    bot.send_message(
        message.chat.id,
        WELCOME_TEXT,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )

if __name__ == "__main__":
    print("✅ Bot ishga tushdi...")
    bot.infinity_polling()
