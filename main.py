
import os
import logging

from telegram import Update, InputSticker
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.error import BadRequest, TelegramError

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ["BOT_TOKEN"]

OWNER_ID = 973952786

ALLOWED_USERS = {
    int(x.strip())
    for x in os.getenv("ALLOWED_USER_IDS", str(OWNER_ID)).split(",")
    if x.strip()
}
ALLOWED_USERS.add(OWNER_ID)

PACK_NAME = "teplo_deda_shared_by_tep1odedabot"
PACK_TITLE = "Teplo Deda ❤️"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт! ❤️ Надсилай мені статичні стікери, "
        "і я додам їх у наш спільний пак!"
    )


async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Твій Telegram ID: {update.effective_user.id}"
    )


async def add_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    sticker = update.message.sticker

    if user.id not in ALLOWED_USERS:
        await update.message.reply_text("У тебе немає доступу ❤️")
        return

    if sticker.is_animated or sticker.is_video:
        await update.message.reply_text(
            "Поки приймаю тільки статичні стікери."
        )
        return

    emoji = sticker.emoji or "🙂"

    new_sticker = InputSticker(
        sticker=sticker.file_id,
        format="static",
        emoji_list=[emoji],
    )

    try:
        try:
            await context.bot.get_sticker_set(PACK_NAME)
            exists = True
        except BadRequest:
            exists = False

        if exists:
            await context.bot.add_sticker_to_set(
                user_id=OWNER_ID,
                name=PACK_NAME,
                sticker=new_sticker,
            )
            message = "Стікер додано до нашого паку! ❤️"
        else:
            await context.bot.create_new_sticker_set(
                user_id=OWNER_ID,
                name=PACK_NAME,
                title=PACK_TITLE,
                stickers=[new_sticker],
            )
            message = (
                "Наш спільний пак створено! ❤️\n"
                f"https://t.me/addstickers/{PACK_NAME}"
            )

        await update.message.reply_text(message)

    except TelegramError as error:
        logging.exception("Sticker error")
        await update.message.reply_text(
            f"Не вдалося додати стікер: {error}"
        )


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("id", get_id))
    app.add_handler(
        MessageHandler(filters.Sticker.ALL, add_sticker)
    )

    app.run_polling()


if __name__ == "__main__":
    main()
