import os, logging, requests, json, time
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# --- Logging setup ---
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

BOT_TOKEN = "7216881081:AAGtmNAA9osKkDwca51KEzsURqwWYrKqSFg"
VIP_CHANNEL_ID = -1002127015507
AFFILIATE_LINK = "https://binolla.com/signup?lid=5469"
API_URL = "https://binolla-checker-api.vercel.app/api/check_trader"  # 👈 replace this

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to *MONSTER VIP BOT*!\n\nPlease send me your *Binolla Trader ID* to verify your account.",
        parse_mode="Markdown"
    )

async def verify_trader(update: Update, context: ContextTypes.DEFAULT_TYPE):
    trader_id = update.message.text.strip()
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        response = requests.get(API_URL, params={"trader_id": trader_id}, headers=headers, timeout=15)
        raw_text = response.text.strip()

        # Debug info
        print("\n[Server Raw Response]:", raw_text)

        if not raw_text:
            await update.message.reply_text("⚠️ Empty response from server. Please try again later.")
            return

        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError:
            await update.message.reply_text("⚠️ Server returned invalid data. Try again later.")
            return

        if not data.get("found"):
            await update.message.reply_text(
                f"❌ Trader ID `{trader_id}` not found.\n\nRegister here:\n{AFFILIATE_LINK}",
                parse_mode="Markdown"
            )
            return

        if not data.get("deposited"):
            await update.message.reply_text("⚠️ You haven't made a deposit yet.")
            return

        await update.message.reply_text("✅ Trader verified successfully! You now have VIP access 🎉")

    except requests.exceptions.Timeout:
        await update.message.reply_text("⚠️ Connection timed out. Please try again later.")
    except requests.exceptions.RequestException as e:
        await update.message.reply_text(f"⚠️ Network error: {e}")
    except OSError:
        await update.message.reply_text("⚠️ System I/O error — likely Termux resource issue. Try restarting Termux.")
    except Exception as e:
        await update.message.reply_text(f"⚠️ Unexpected error: {e}")

def main():
    print("🚀 MONSTER VIP BOT is starting...")
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, verify_trader))
    app.run_polling()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("🛑 Bot stopped manually.")
        time.sleep(1)