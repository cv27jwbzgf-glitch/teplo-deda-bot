
import os
import logging
import random
from datetime import date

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

# Дата початку ваших стосунків
RELATIONSHIP_START_DATE = date(2026, 11, 1)


# =========================
# START
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт! ❤️\n\n"
        "Це наш спільний стікерпак!\n"
        "Надсилай мені статичні стікери, і я додам їх у наш пак.\n\n"
        "Команда /help покаже всі можливості бота 🥰"
    )


# =========================
# HELP
# =========================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❤️ НАШ СПІЛЬНИЙ БОТ ❤️\n\n"

        "🎨 СТІКЕРИ:\n"
        "Просто надішли стікер — він додасться до паку.\n"
        "/delete — видалити стікер (відповіддю на нього).\n\n"

        "🎲 ІГРИ:\n"
        "/duel — випадковий переможець двобою.\n"
        "/coin — підкинути монетку.\n\n"

        "❤️ НАША ІСТОРІЯ:\n"
        "/days — скільки днів ми разом.\n\n"

        "ℹ️ ІНШЕ:\n"
        "/start — привітання.\n"
        "/help — список команд.\n"
        "/id — дізнатися свій Telegram ID.\n\n"

        "Люблю тебе ❤️"
    )


# =========================
# TELEGRAM ID
# =========================

async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Твій Telegram ID: {update.effective_user.id}"
    )


# =========================
# ADD STICKER
# =========================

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
        except BadRequest as error:
            if "not found" not in str(error).lower():
                raise
            exists = False

        if exists:
            await context.bot.add_sticker_to_set(
                user_id=OWNER_ID,
                name=PACK_NAME,
                sticker=new_sticker,
            )

            message = "Стікер додано до нашого паку, люблю тебе, моя розумниця ❤️"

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


# =========================
# DELETE STICKER
# =========================

async def delete_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if user.id not in ALLOWED_USERS:
        await message.reply_text("Спердаляй курво!")
        return

    if not message.reply_to_message:
        await message.reply_text(
            "Щоб видалити стікер, відповідай командою /delete "
            "на повідомлення зі стікером."
        )
        return

    sticker = message.reply_to_message.sticker

    if not sticker:
        await message.reply_text("У повідомленні немає стікера.")
        return

    try:
        sticker_set = await context.bot.get_sticker_set(PACK_NAME)

        sticker_in_pack = next(
            (
                s for s in sticker_set.stickers
                if s.file_unique_id == sticker.file_unique_id
            ),
            None
        )

        if sticker_in_pack is None:
            await message.reply_text("Цього стікера немає в нашому паку ☹️")
            return

        await context.bot.delete_sticker_from_set(
            sticker_in_pack.file_id
        )

        await message.reply_text(
            "Тепер твоя жопка в небезпеці😇"
        )

    except TelegramError as error:
        logging.exception("Delete sticker error")
        await message.reply_text(
            f"Не вдалося видалити стікер: {error}"
        )


# =========================
# DUEL
# =========================

async def duel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ALLOWED_USERS:
        await update.message.reply_text("У тебе немає доступу ❤️")
        return

    winner = random.choice([
        "Перший учасник 🏆",
        "Другий учасник 🏆"
    ])

    await update.message.reply_text(
        "⚔️ ДВОБІЙ ПОЧИНАЄТЬСЯ!\n\n"
        "🥁 Барабанний дріб...\n\n"
        f"🏆 Переможець: {winner}\n\n"
        "Трахнемо жопу програвшого 😈❤️"
    )


# =========================
# COIN
# =========================

async def coin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ALLOWED_USERS:
        await update.message.reply_text("У тебе немає доступу ❤️")
        return

    result = random.choice([
        "🦅 ОРЕЛ!",
        "👑 РЕШКА!"
    ])

    await update.message.reply_text(
        f"🪙 Монетка підлетіла...\n\n"
        f"{result}"
    )


# =========================
# DAYS TOGETHER
# =========================

async def days_together(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ALLOWED_USERS:
        await update.message.reply_text("У тебе немає доступу ❤️")
        return

    today = date.today()
    days = (today - RELATIONSHIP_START_DATE).days

    if days < 0:
        await update.message.reply_text(
            "Ваша спільна історія ще не почалася ❤️\n"
            "Але вона вже зовсім близько 🥰"
        )
        return

    await update.message.reply_text(
        f"❤️ ВАША ІСТОРІЯ ❤️\n\n"
        f"Ви разом уже {days} днів!\n\n"
        f"Дата початку: 01.11.2026\n\n"
        "І це тільки початок нашої історії 🥰"
    )


# =========================
# MAIN
# =========================

def main():
    app = Application.builder().token(TOKEN).build()

    # Реєстрація команд
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("id", get_id))

    app.add_handler(CommandHandler("delete", delete_sticker))
    app.add_handler(CommandHandler("remove", delete_sticker))

    app.add_handler(CommandHandler("duel", duel))
    app.add_handler(CommandHandler("coin", coin))
    app.add_handler(CommandHandler("days", days_together))

    # Автоматичне додавання стікерів
    app.add_handler(
        MessageHandler(filters.Sticker.ALL, add_sticker)
    )

    app.run_polling()


if __name__ == "__main__":
    main()
