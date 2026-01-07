import logging
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
import sympy as sp


BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("""
        Hi! I'm your math calculator bot.\n\n
        Just send me any math expression like:\n
        2 + 3 * 4\n
        sin(30 degrees)\n
        sqrt(16) + log(100)\n
        pi * e^2\n\n
        Type /help for more examples!
    """)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Supported functions:\n"
        "sin, cos, tan, asin, acos, atan\n"
        "sqrt, log (base 10), ln (natural log), exp\n"
        "pi, e\n"
        "^ or ** for power\n\n"
        "Examples:\n"
        "2^10\n"
        "sin(pi/6)\n"
        "cos(45 degrees)\n"
        "sqrt(144) + 10\n"
        "(5 + 3) * 2^3"
    )

async def calculate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    try:
        # Replace x or * with Python multiply (*)
        expr = text.replace("x", "*").replace("*", "*")  # safe

        # Replace ^ with ** for power
        expr = expr.replace("^", "**")
        expr = expr.replace("×", "*")

        result = sp.sympify(expr, evaluate=True)

        # Format result
        if result.is_integer:
            result_str = str(int(result))
        else:
            result_str = f"{float(result):.10g}"

        reply = f"{text} = **{result_str}**"

        await update.message.reply_text(reply, parse_mode="Markdown")

        # Forward to you
        if CHAT_ID:
            await context.bot.send_message(
                chat_id=CHAT_ID,
                text=f"User {update.effective_user.id} (@{update.effective_user.username or 'no username'}):\n{text}\n→ {result_str}"
            )

    except sp.SympifyError:
        await update.message.reply_text("Invalid expression! Try again.\nUse x for multiply (e.g. 2x3) and ^ for power (e.g. 2^3)")
    except Exception as e:
        await update.message.reply_text(f"Oops! Error: {str(e)}")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, calculate))

    print("Bot is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()