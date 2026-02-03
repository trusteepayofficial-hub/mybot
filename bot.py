import asyncio
import os

from telegram import InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import Application, MessageHandler, CommandHandler, CallbackQueryHandler, filters

from utils.db import save_user_info, save_message, get_chat_history
from utils.user_info import extract_user_info
from utils.formatter import format_chat_history

TOKEN = "8284572105:AAHW8yrEAlrEGUQIRhuOldiXocl2uxdoTcM"
ADMIN_ID = 7878531856


# -------------------- START --------------------
async def start(update, context):
    user = update.message.from_user

    user_info = extract_user_info(user)
    save_user_info(**user_info)

    await context.bot.send_message(
        chat_id=user.id,
        text="Hello! 👋\nYour message will be answered soon."
    )


# -------------------- USER MESSAGE HANDLER --------------------
async def user_message(update, context):
    user = update.message.from_user
    text = update.message.text

    user_info = extract_user_info(user)
    save_user_info(**user_info)

    save_message(user.id, "user", text)

    msg = (
        "📩 **New Message Received**\n\n"
        f"👤 **Name:** {user.first_name} {user.last_name or ''}\n"
        f"🔗 **Username:** @{user.username or 'N/A'}\n"
        f"🆔 **User ID:** {user.id}\n"
        f"🌐 **Language:** {user.language_code or 'N/A'}\n\n"
        f"💬 **Message:**\n{text}"
    )

    await context.bot.send_message(chat_id=ADMIN_ID, text=msg, parse_mode="Markdown")


# -------------------- ADMIN REPLY --------------------
async def admin_reply(update, context):
    if not update.message.reply_to_message:
        return

    orig = update.message.reply_to_message.text

    if "User ID:" in orig:
        try:
            user_id = int(orig.split("User ID:")[1].split("\n")[0].strip())
        except:
            return

        reply_text = update.message.text
        save_message(user_id, "admin", reply_text)

        await context.bot.send_message(chat_id=user_id, text=reply_text)


# -------------------- HISTORY COMMAND --------------------
async def history(update, context):
    if update.message.from_user.id != ADMIN_ID:
        return

    try:
        user_id = int(context.args[0])
    except:
        await update.message.reply_text("Usage: /history user_id")
        return

    data = get_chat_history(user_id)
    formatted, total_pages = format_chat_history(data, 1)

    keyboard = [
        [InlineKeyboardButton("➡ Next", callback_data=f"next|{user_id}|1|{total_pages}")]
    ]

    await update.message.reply_text(formatted, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))


# -------------------- PAGINATION HANDLER --------------------
async def page_handler(update, context):
    query = update.callback_query
    await query.answer()

    action, user_id, page, total = query.data.split("|")
    user_id = int(user_id)
    page = int(page)
    total = int(total)

    if action == "next":
        page += 1
    if action == "prev":
        page -= 1

    data = get_chat_history(user_id)
    formatted, total_pages = format_chat_history(data, page)

    keyboard = []

    if page > 1:
        keyboard.append([InlineKeyboardButton("⬅ Previous", callback_data=f"prev|{user_id}|{page}|{total_pages}")])

    if page < total_pages:
        keyboard.append([InlineKeyboardButton("➡ Next", callback_data=f"next|{user_id}|{page}|{total_pages}")])

    await query.edit_message_text(formatted, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))


# -------------------- MAIN --------------------
async def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("history", history))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.User(ADMIN_ID), user_message))
    app.add_handler(MessageHandler(filters.User(ADMIN_ID), admin_reply))

    app.add_handler(CallbackQueryHandler(page_handler))

    print("🔥 Premium Telegram Bot Running...")

    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
