
import os
import logging
import random
import uuid
from datetime import date

from telegram import (
    Update,
    InputSticker,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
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

RELATIONSHIP_START_DATE = date(2026, 11, 1)


# =====================================
# НАЛАШТУВАННЯ ДУЕЛІ
# =====================================

duels = {}
active_duel_id = None


# =====================================
# START
# =====================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт! ❤️\n\n"
        "Це наш спільний стікерпак!\n"
        "Надсилай мені статичні стікери, і я додам їх у наш пак.\n\n"
        "Хочеш позмагатися? Використовуй /duel ⚔️\n"
        "Команда /help покаже всі можливості бота 🥰"
    )


# =====================================
# HELP
# =====================================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❤️ НАШ СПІЛЬНИЙ БОТ ❤️\n\n"

        "🎨 СТІКЕРИ:\n"
        "Просто надішли стікер — він додасться до паку.\n"
        "/delete — видалити стікер (відповіддю на нього).\n\n"

        "🎲 ІГРИ:\n"
        "/duel — викликати одне одного на дуель.\n"
        "/coin — вирішуємо чим займемось, якщо у нас різні бажання.\n\n"

        "❤️ НАША ІСТОРІЯ:\n"
        "/days — скільки днів ми разом.\n\n"

        "ℹ️ ІНШЕ:\n"
        "/start — привітання.\n"
        "/help — список команд.\n"
        "/id — дізнатися свій Telegram ID.\n\n"

        "Люблю тебе ❤️"
    )


# =====================================
# TELEGRAM ID
# =====================================

async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Твій Telegram ID: {update.effective_user.id}"
    )


# =====================================
# ADD STICKER
# =====================================

async def add_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if user.id not in ALLOWED_USERS:
        await message.reply_text("У тебе немає доступу ❤️")
        return

    if not message.reply_to_message:
        await message.reply_text(
            "Щоб додати стікер, відповідай командою /add "
            "на повідомлення зі стікером."
        )
        return

    sticker = message.reply_to_message.sticker

    if not sticker:
        await message.reply_text("У повідомленні немає стікера.")
        return

    if sticker.is_animated or sticker.is_video:
        await message.reply_text(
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

            message_text = (
                "Стікер додано до нашого паку. "
                "Люблю тебе, моя розумнице! ❤️"
            )

        else:
            await context.bot.create_new_sticker_set(
                user_id=OWNER_ID,
                name=PACK_NAME,
                title=PACK_TITLE,
                stickers=[new_sticker],
            )

            message_text = (
                "Наш спільний пак створено! ❤️\n"
                f"https://t.me/addstickers/{PACK_NAME}"
            )

        await message.reply_text(message_text)

    except TelegramError as error:
        logging.exception("Sticker error")
        await message.reply_text(
            f"Не вдалося додати стікер: {error}"
        )


# =====================================
# DELETE STICKER
# =====================================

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
            await message.reply_text(
                "Цього стікера немає в нашому паку ☹️"
            )
            return

        await context.bot.delete_sticker_from_set(
            sticker_in_pack.file_id
        )

        await message.reply_text(
            "Тепер твоя жопка в небезпеці 😇"
        )

    except TelegramError as error:
        logging.exception("Delete sticker error")
        await message.reply_text(
            f"Не вдалося видалити стікер: {error}"
        )


# =====================================
# DUEL — СТВОРЕННЯ ВИКЛИКУ
# =====================================

async def duel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global active_duel_id

    user = update.effective_user
    message = update.message

    if user.id not in ALLOWED_USERS:
        await message.reply_text("У тебе немає доступу ❤️")
        return

    # Гра запускається тільки в приватному чаті з ботом.
    if update.effective_chat.type != "private":
        await message.reply_text(
            "Запускай дуель у приватному чаті зі мною ❤️"
        )
        return

    if active_duel_id is not None:
        await message.reply_text(
            "⚔️ Зараз уже є активна або очікувана дуель!\n"
            "Спочатку завершіть її ❤️"
        )
        return

    opponent_id = next(
        uid for uid in ALLOWED_USERS if uid != user.id
    )

    duel_id = uuid.uuid4().hex[:12]

    duels[duel_id] = {
        "challenger": user.id,
        "opponent": opponent_id,
        "status": "pending",
    }

    active_duel_id = duel_id

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "⚔️ Прийняти виклик!",
                callback_data=f"duel:accept:{duel_id}",
            ),
            InlineKeyboardButton(
                "❌ Дати задню",
                callback_data=f"duel:decline:{duel_id}",
            ),
        ]
    ])

    try:
        await context.bot.send_message(
            chat_id=opponent_id,
            text=(
                "⚔️ ТЕБЕ ВИКЛИКАЛИ НА ДУЕЛЬ!\n\n"
                f"Гравець: {user.first_name}\n\n"
                "Ти готова прийняти виклик? 😈❤️"
            ),
            reply_markup=keyboard,
        )

        await message.reply_text(
            "⚔️ Виклик відправлено!\n\n"
            "Чекаємо, поки сонечко його прийме ❤️"
        )

    except TelegramError:
        duels.pop(duel_id, None)
        active_duel_id = None

        await message.reply_text(
            "Не вдалося надіслати запрошення 😔\n\n"
            "Попроси другого гравця відкрити бота "
            "і натиснути /start. Після цього спробуй знову."
        )


# =====================================
# DUEL — ОБРОБКА КНОПОК
# =====================================

async def duel_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    global active_duel_id

    query = update.callback_query
    user = update.effective_user

    await query.answer()

    if user.id not in ALLOWED_USERS:
        await query.answer(
            "У тебе немає доступу ❤️",
            show_alert=True,
        )
        return

    parts = query.data.split(":")
    action = parts[1]
    duel_id = parts[2]

    game = duels.get(duel_id)

    if game is None:
        await query.answer(
            "Ця дуель уже не існує.",
            show_alert=True,
        )
        return

    challenger = game["challenger"]
    opponent = game["opponent"]

    # Прийняття виклику
    if action == "accept":
        if user.id != opponent:
            await query.answer(
                "Це запрошення адресоване іншому гравцю!",
                show_alert=True,
            )
            return

        if game["status"] != "pending":
            await query.answer(
                "Цей виклик уже неактивний.",
                show_alert=True,
            )
            return

        game["status"] = "active"

        attack_keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "⚔️ АТАКУВАТИ!",
                    callback_data=f"duel:attack:{duel_id}",
                )
            ]
        ])

        for player_id in (challenger, opponent):
            await context.bot.send_message(
                chat_id=player_id,
                text=(
                    "🔥 ДУЕЛЬ ПОЧИНАЄТЬСЯ!\n\n"
                    "Обидва гравці готові?\n\n"
                    "Натисни кнопку нижче!\n"
                    "Хто першим натисне ʼʼАтакуватиʼʼ — той переможе! 😈"
                ),
                reply_markup=attack_keyboard,
            )

        return

    # Відмова від виклику
    if action == "decline":
        if user.id != opponent:
            await query.answer(
                "Тільки запрошений гравець може відмовитися.",
                show_alert=True,
            )
            return

        if game["status"] != "pending":
            return

        game["status"] = "declined"
        active_duel_id = None

        for player_id in (challenger, opponent):
            await context.bot.send_message(
                chat_id=player_id,
                text="❌ Виклик відхилено.\nМожливо, іншим разом ❤️",
            )

        return

    # Атака — перемога першого, хто натиснув
    if action == "attack":
        if user.id not in (challenger, opponent):
            return

        if game["status"] != "active":
            await query.answer(
                "Дуель уже завершена!",
                show_alert=True,
            )
            return

        game["status"] = "finished"
        active_duel_id = None

        loser_id = (
            opponent if user.id == challenger else challenger
        )

        await query.answer("Ти переміг! 🏆")

        for player_id in (challenger, opponent):
            if player_id == user.id:
                text = (
                    "🏆 ТИ ПЕРЕМІГ!\n\n"
                    "⚔️ Ти першим завдав удару!\n"
                    "Тепер трахни програвшого в жопу😈"
                )
            else:
                text = (
                    "Тепер тебе трахнуть в жопу💀😇"
                    "У суперника виявилась сама швидка рука на дикому заході😩"
                    "Реванш? 😏"
                )

            await context.bot.send_message(
                chat_id=player_id,
                text=text,
            )

        logging.info(
            "Duel finished. Winner: %s, loser: %s",
            user.id,
            loser_id,
        )


# =====================================
# COIN
# =====================================

async def coin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ALLOWED_USERS:
        await update.message.reply_text("У тебе немає доступу ❤️")
        return

    result = random.choice([
        "Дашенька🥰",
        "Зеновій",
    ])

    await update.message.reply_text(
        f"Робим те що хоче...\n\n{result}"
    )


# =====================================
# DAYS TOGETHER
# =====================================

async def days_together(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if update.effective_user.id not in ALLOWED_USERS:
        await update.message.reply_text("Спердаляй курво😡")
        return

    today = date.today()
    days = (today - RELATIONSHIP_START_DATE).days

    if days < 0:
        await update.message.reply_text(
            "помилка🫠"
            "помилка🫠"
        )
        return

    await update.message.reply_text(
        "❤️ НАША ІСТОРІЯ ❤️\n\n"
        f"Ви разом уже {days} днів!\n\n"
        "Дата початку: 01.11.2026\n\n"
        "І це тільки початок нашої історії 🥰"
    )


# =====================================
# MAIN
# =====================================

def main():
    app = Application.builder().token(TOKEN).build()

    # Команди
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("id", get_id))

    app.add_handler(CommandHandler("add", add_sticker))
    app.add_handler(CommandHandler("delete", delete_sticker))
    app.add_handler(CommandHandler("remove", delete_sticker))

    app.add_handler(CommandHandler("duel", duel))
    app.add_handler(CommandHandler("coin", coin))
    app.add_handler(CommandHandler("days", days_together))

    # Кнопки дуелі
    app.add_handler(
        CallbackQueryHandler(duel_callback, pattern=r"^duel:")
    )

    # Автоматичне додавання стікерів вимкнено.
    # Тепер стікери додаються тільки через /add у відповіді.

    logging.info("Bot started successfully!")
    app.run_polling()


if __name__ == "__main__":
    main()
