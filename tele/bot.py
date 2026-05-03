from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import re
import math
import os

TOKEN = os.getenv("8636468561:AAF5cA0LT8s-GJ4HvBgRBCJfx0rFAAkGMC0")

# Password strength + crack time
def analyze_password(password):
    score = 0
    charset = 0

    length = len(password)

    # Checks
    if re.search(r"[a-z]", password):
        score += 2
        charset += 26
    if re.search(r"[A-Z]", password):
        score += 2
        charset += 26
    if re.search(r"\d", password):
        score += 2
        charset += 10
    if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        score += 2
        charset += 32

    if length >= 12:
        score += 2
    elif length >= 8:
        score += 1

    # Limit score to 10
    score = min(score, 10)

    # Crack time estimation
    if charset == 0:
        return score, "Very weak"

    combinations = charset ** length
    guesses_per_sec = 1_000_000_000  # 1 billion guesses/sec
    seconds = combinations / guesses_per_sec

    # Convert time
    if seconds < 60:
        time_str = f"{int(seconds)} seconds"
    elif seconds < 3600:
        time_str = f"{int(seconds/60)} minutes"
    elif seconds < 86400:
        time_str = f"{int(seconds/3600)} hours"
    elif seconds < 31536000:
        time_str = f"{int(seconds/86400)} days"
    else:
        time_str = f"{int(seconds/31536000)} years"

    return score, time_str


# Command: /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Send /check yourpassword 🔐\nExample: /check Test@123"
    )


# Command: /check
async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Usage: /check password")
        return

    password = context.args[0]
    score, crack_time = analyze_password(password)

    # Strength label
    if score >= 8:
        strength = "✅ Strong"
    elif score >= 5:
        strength = "⚠️ Medium"
    else:
        strength = "❌ Weak"

    response = f"""
🔐 Password Analysis

Password: {password}

Strength: {strength}
Score: {score}/10

⏳ Estimated Crack Time:
{crack_time}
"""

    await update.message.reply_text(response)


# Run bot
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("check", check))

app.run_polling()
