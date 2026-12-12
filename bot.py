# @Bbcbestbot - Control Bot - Monitoring only, NO fake views
# Token @BotFather se lo: /newbot ya purane bot ka token
# .env ya yahan neeche daalo
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

BOT_TOKEN = "APNA_BOT_TOKEN_YAHAN_DAALO"  # @BotFather se

# Mode save hoga target_channel.txt aur target_post.txt me
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("📢 Channel Mode", callback_data="channel")],
          [InlineKeyboardButton("🎯 Single Post Mode", callback_data="single")],
          [InlineKeyboardButton("📊 Status", callback_data="status")]]
    ]
    await update.message.reply_text(
        "Bbcbestbot - Control Panel\n\n1️⃣ Channel Mode: Channel ka link do, uski har nayi post track hogi.\n2️⃣ Single Post Mode: Ek post ka link do, sirf wahi post track hogi.",
        reply_markup=InlineKeyboardMarkup(kb))

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "channel":
        context.user_data["mode"] = "channel"
        await q.message.reply_text("Channel ka link bhejo, jaise: https://t.me/channelname")
    elif q.data == "single":
        context.user_data["mode"] = "single"
        await q.message.reply_text("Ek post ka link bhejo, jaise: https://t.me/channelname/123")
    elif q.data == "status":
        try:
            ch = open("target_channel.txt").read().strip()
        except: ch = "set nahi"
        try:
            p = open("target_post.txt").read().strip()
        except: p = "set nahi"
        await q.message.reply_text(f"Status:\nChannel: {ch}\nSingle Post: {p}")

async def on_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    mode = context.user_data.get("mode", "channel")
    if mode == "single":
        open("target_post.txt","w").write(text)
        await update.message.reply_text(f"✅ Single Post set ho gaya:\n{text}\nAb sirf isi post ko track karenge.")
    else:
        open("target_channel.txt","w").write(text)
        await update.message.reply_text(f"✅ Channel set ho gaya:\n{text}\nAb iski har nayi post track hogi. main.py restart karo.")

if __name__ == "__main__":
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_link))
    print("Bot chal raha hai @Bbcbestbot")
    app.run_polling()
