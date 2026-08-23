import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

# ═══════════════════════════════════════
#  تنظیمات اصلی
# ═══════════════════════════════════════
TOKEN = os.environ.get("BOT_TOKEN", "")
ADMIN_ID = 119164583
CARD_NUMBER = "6104-3373-6788-7054"
CARD_OWNER = "عیسی مردی"
PRICE = "300,000 تومان"

# فایل جزوه — بعد از آپلود در تلگرام پر کنید
PDF_COMPLETE = os.environ.get("PDF_FILE_ID", "")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ═══════════════════════════════════════
#  /start
# ═══════════════════════════════════════
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    msg = (
        f"سلام {user.first_name} عزیز 👋\n\n"
        "به ربات فروش جزوات *Piping Studio* خوش آمدید 🎓\n\n"
        "📚 *جزوه کامل پایپینگ و بازرسی فنی*\n"
        "شامل: پایپینگ · جوشکاری · NDT · QC · استانداردهای ASME و API\n\n"
        f"💰 قیمت: *{PRICE}*\n\n"
        "برای خرید روی دکمه زیر کلیک کنید 👇"
    )
    keyboard = [[InlineKeyboardButton("🛒 خرید جزوه — ۳۰۰,۰۰۰ تومان", callback_data="buy")]]
    await update.message.reply_text(
        msg,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

# ═══════════════════════════════════════
#  دکمه خرید
# ═══════════════════════════════════════
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "buy":
        msg = (
            "📖 *جزوه کامل پایپینگ و بازرسی فنی*\n\n"
            "✅ شامل:\n"
            "• ۷ فصل پایپینگ صنعتی\n"
            "• ۶ فصل جوشکاری\n"
            "• استانداردهای ASME B31.3، API، NACE\n"
            "• فرم‌های QC و ITP\n\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "💳 *اطلاعات پرداخت:*\n\n"
            f"شماره کارت:\n`{CARD_NUMBER}`\n\n"
            f"به نام: *{CARD_OWNER}*\n"
            f"مبلغ: *{PRICE}*\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "📸 *بعد از واریز:*\n"
            "تصویر رسید پرداخت را همین‌جا ارسال کنید\n"
            "⏱ در کمتر از ۳۰ دقیقه جزوه ارسال می‌شود 🚀"
        )
        await query.edit_message_text(msg, parse_mode="Markdown")

# ═══════════════════════════════════════
#  دریافت رسید از کاربر
# ═══════════════════════════════════════
async def receipt_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_id = update.effective_chat.id

    # پیام تأیید به کاربر
    await update.message.reply_text(
        "✅ رسید شما دریافت شد!\n\n"
        "⏳ در حال بررسی پرداخت هستیم...\n"
        "حداکثر ۳۰ دقیقه دیگر جزوه برایتان ارسال می‌شود 🎉\n\n"
        "با تشکر — Piping Studio 🔧"
    )

    # اطلاع‌رسانی به ادمین
    admin_msg = (
        "🔔 *رسید جدید دریافت شد!*\n\n"
        f"👤 نام: {user.first_name} {user.last_name or ''}\n"
        f"🆔 یوزرنیم: @{user.username or 'ندارد'}\n"
        f"🔢 Chat ID: `{chat_id}`\n\n"
        "برای ارسال یا رد کردن انتخاب کنید:"
    )
    keyboard = [
        [InlineKeyboardButton("✅ تأیید و ارسال جزوه", callback_data=f"send_{chat_id}")],
        [InlineKeyboardButton("❌ رد کردن", callback_data=f"reject_{chat_id}")]
    ]

    # فوروارد رسید به ادمین
    await context.bot.forward_message(
        chat_id=ADMIN_ID,
        from_chat_id=chat_id,
        message_id=update.message.message_id
    )
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=admin_msg,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

# ═══════════════════════════════════════
#  ادمین: تأیید یا رد
# ═══════════════════════════════════════
async def admin_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    if query.from_user.id != ADMIN_ID:
        await query.answer("⛔ دسترسی ندارید", show_alert=True)
        return

    await query.answer()
    data = query.data

    if data.startswith("send_"):
        buyer_id = int(data.split("_")[1])

        if PDF_COMPLETE:
            await context.bot.send_document(
                chat_id=buyer_id,
                document=PDF_COMPLETE,
                caption=(
                    "🎉 *جزوه کامل پایپینگ و بازرسی فنی*\n\n"
                    "با تشکر از خرید شما 🙏\n"
                    "موفق باشید — Piping Studio 🔧"
                ),
                parse_mode="Markdown"
            )
        else:
            await context.bot.send_message(
                chat_id=buyer_id,
                text=(
                    "🎉 پرداخت شما تأیید شد!\n\n"
                    "لینک دانلود جزوه:\n"
                    "https://eissamaredi-ai.github.io/piping-academy-QC/"
                )
            )

        await query.edit_message_text(f"✅ جزوه به کاربر {buyer_id} ارسال شد.")

    elif data.startswith("reject_"):
        buyer_id = int(data.split("_")[1])
        await context.bot.send_message(
            chat_id=buyer_id,
            text=(
                "❌ متأسفانه رسید پرداخت شما تأیید نشد.\n\n"
                "لطفاً دوباره تصویر رسید را ارسال کنید\n"
                "یا با ما تماس بگیرید: @Eissa_kho"
            )
        )
        await query.edit_message_text(f"❌ پرداخت کاربر {buyer_id} رد شد.")

# ═══════════════════════════════════════
#  /send برای ادمین — دستی
#  مثال: /send 119164583
# ═══════════════════════════════════════
async def send_manual(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    if not context.args:
        await update.message.reply_text("استفاده: /send <chat_id>")
        return

    buyer_id = int(context.args[0])
    if PDF_COMPLETE:
        await context.bot.send_document(
            chat_id=buyer_id,
            document=PDF_COMPLETE,
            caption="🎉 جزوه کامل پایپینگ — Piping Studio 🔧"
        )
        await update.message.reply_text(f"✅ ارسال شد به {buyer_id}")
    else:
        await update.message.reply_text("⚠️ فایل PDF هنوز تنظیم نشده!")

# ═══════════════════════════════════════
#  راه‌اندازی
# ═══════════════════════════════════════
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("send", send_manual))
    app.add_handler(CallbackQueryHandler(button_handler, pattern="^buy$"))
    app.add_handler(CallbackQueryHandler(admin_action, pattern="^(send_|reject_)"))
    app.add_handler(MessageHandler(
        filters.PHOTO | filters.Document.ALL,
        receipt_handler
    ))

    logger.info("ربات Piping Studio شروع به کار کرد ✅")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
