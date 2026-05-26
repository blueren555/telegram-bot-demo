import gspread
from google.oauth2.service_account import Credentials

from telegram import (
    Update,
    ReplyKeyboardMarkup,
)

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

TOKEN = "8869397065:AAEjaRnOIZdVjqpKR85_m-caBLgs7ZU79e8"
ADMIN_ID = 1671590209
# Google Sheets Setup
scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

import os
import json

google_creds = json.loads(
    os.getenv("GOOGLE_CREDENTIALS")
)

creds = Credentials.from_service_account_info(
    google_creds,
    scopes=scope
)

client = gspread.authorize(creds)

sheet = client.open("Telegram Bot Data").sheet1

# 状态
NAME, CONTACT, REQUEST = range(3)


# 主菜单
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        ["📌 What Can You Do"],
        ["🛠 Demo Features"],
        ["💡 Custom Bot Request"],
        ["🛒 Order Now"],
    ]

    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

    text = """
Welcome 👋

I can help you build custom Telegram automation bots.

Choose an option below to explore more.
"""

    await update.message.reply_text(
        text,
        reply_markup=reply_markup
    )


# What Can You Do
async def help_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = """
🤖 Telegram Bot Available Services

• Data Collection Send To You
• Auto Reply About Some Question
• Order Management Bot
• Google Sheets Integration (Coming Soon)
"""

    await update.message.reply_text(text)


# Demo Features
async def demo_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        ["📝 Submit Demo Form"],
        ["🔙 Back"],
    ]

    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

    await update.message.reply_text(
        "Choose a demo feature below.",
        reply_markup=reply_markup
    )


# 开始填写表单
async def demo_form(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "Please enter your name:"
    )

    return NAME


# 获取名字
async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):

    context.user_data["name"] = update.message.text

    await update.message.reply_text(
        "Please enter your contact:"
    )

    return CONTACT


# 获取联系方式
async def get_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):

    context.user_data["contact"] = update.message.text

    await update.message.reply_text(
        "Please describe what kind of bot you need:"
    )

    return REQUEST


# 获取需求
async def get_request(update: Update, context: ContextTypes.DEFAULT_TYPE):

    context.user_data["request"] = update.message.text

    name = context.user_data["name"]
    contact = context.user_data["contact"]
    request = context.user_data["request"]

    # 发给管理员
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"""
📥 New Demo Submission

👤 Name:
{name}

📞 Contact:
{contact}

💡 Request:
{request}
"""
    )

    # 写入 Google Sheets
    sheet.append_row([
        name,
        contact,
        request
    ])

    await update.message.reply_text(
        "✅ Your request has been submitted successfully!"
    )

    return ConversationHandler.END

# Custom Bot Request
async def custom_request(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = """
I will customize and develop a Telegram bot based on your needs and workflow.

You can share:
• Your current workflow
• Features you would like to automate

I’ll try to create a Telegram bot solution that suits your needs.
"""

    await update.message.reply_text(text)


# Order
async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = """
🛒 Order Now

You can place your order or contact me through Fiverr:

https://l1nq.com/jefforder
"""

    await update.message.reply_text(text)


# 返回主菜单
async def back_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)


# 取消
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text("Cancelled.")

    return ConversationHandler.END


# Main
def main():

    app = Application.builder().token(TOKEN).build()

    # 表单系统
    conv_handler = ConversationHandler(
        entry_points=[
            MessageHandler(
                filters.TEXT & filters.Regex("^📝 Submit Demo Form$"),
                demo_form
            )
        ],

        states={

            NAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_name
                )
            ],

            CONTACT: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_contact
                )
            ],

            REQUEST: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_request
                )
            ],
        },

        fallbacks=[
            CommandHandler("cancel", cancel)
        ],
    )

    app.add_handler(CommandHandler("start", start))

    app.add_handler(conv_handler)

    app.add_handler(
        MessageHandler(
            filters.TEXT & filters.Regex("^📌 What Can You Do$"),
            help_menu
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & filters.Regex("^🛠 Demo Features$"),
            demo_menu
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & filters.Regex("^💡 Custom Bot Request$"),
            custom_request
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & filters.Regex("^🛒 Order Now$"),
            contact
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & filters.Regex("^🔙 Back$"),
            back_menu
        )
    )

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()