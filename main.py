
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
    973952786,
    1043611495,
}

PACK_NAME = "teplo_deda_shared_by_tep1odedabot"
PACK_TITLE = "Teplo Deda ❤️"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт! ❤️ Надсилай мені статичні стікери, "
        "і я додам їх у наш спільний пак!\n\n"
        "Щоб видалити стікер, відповідай на нього командою /delete."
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
            message = "Стікер додано до нашого паку, люблю тебе,моя розумниця ❤️"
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


async def delete_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    # Перевірка доступу
    if user.id not in ALLOWED_USERS:
        await message.reply_text("Спердаляй, ти не достойний!")
        return

    # Перевірка відповіді на повідомлення
    if not message.reply_to_message:
        await message.reply_text(
            "Щоб видалити стікер, відповідай командою /delete "
            "на повідомлення зі стікером."
        )
        return

    sticker = message.reply_to_message.sticker

    if not sticker:
        await message.reply_text(
            "У повідомленні немає стікера."
        )
        return

    try:
        # Отримуємо наш пак
        sticker_set = await context.bot.get_sticker_set(PACK_NAME)

        # Шукаємо стікер саме в нашому паку
        sticker_in_pack = next(
            (
                s for s in sticker_set.stickers
                if s.file_unique_id == sticker.file_unique_id
            ),
            None
        )

        if sticker_in_pack is None:
            await message.reply_text(
                "Цього стікера нема☹️."
            )
            return

        # Видаляємо стікер
        await context.bot.delete_sticker_from_set(
            sticker_in_pack.file_id
        )

        await message.reply_text(
            "Тепер твоя жопка в небезпеці😇🥰"
        )

    except TelegramError as error:
        logging.exception("Delete sticker error")
        await message.reply_text(
            f"Не вдалося видалити стікер: {error}"
        )


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("id", get_id))
    app.add_handler(CommandHandler("delete", delete_sticker))

    app.add_handler(
        MessageHandler(filters.Sticker.ALL, add_sticker)
    )

    app.run_polling()


if __name__ == "__main__":
    main()
