import os
import random
import logging
import asyncio
from aiogram import Bot, Dispatcher, types, F, Router
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.client.default import DefaultBotProperties


TOKEN = "8337316132:AAFfj5uteUAXAKwRzWxbMz3mnbtmhDdCjLE"

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


LITERATURE_DB = [
    {
        "title": 'А.П. Чехов "Человек в футляре"',
        "volume": 12,
        "emotion": "Страх",
        "topic": "Почему человек может бояться высказать свою позицию?"
    },
    {
        "title": 'А.П. Чехов "Хамелеон"',
        "volume": 8,
        "emotion": "Гнев",
        "topic": "Как характеризуют человека средства, которые он выбирает для достижения своих целей?"
    },
    {
        "title": 'А.И. Куприн "Чудесный доктор"',
        "volume": 16,
        "emotion": "Радость",
        "topic": "В чём заключается сила доброты?"
    },
    {
        "title": 'А.И. Куприн "Куст сирени"',
        "volume": 14,
        "emotion": "Радость",
        "topic": "Согласны ли Вы с утверждением А. де Сент-Экзюпери: «Любить – это не значит смотреть друг на друга, любить – это значит вместе смотреть в одном направлении»?"
    },
    {
        "title": 'М. Горький "Старуха Изергиль" (легенда о Данко)',
        "volume": 18,
        "emotion": "Радость",
        "topic": "Во имя чего человек может идти на самопожертвование?"
    },
    {
        "title": 'И.С. Тургенев "Ася"',
        "volume": 45,
        "emotion": "Грусть",
        "topic": "Почему любовь не всегда приносит счастье?"
    },
    {
        "title": 'А.С. Пушкин "Станционный смотритель"',
        "volume": 22,
        "emotion": "Грусть",
        "topic": "Важно ли человеку получить родительское напутствие?"
    },
    {
        "title": 'М.А. Шолохов "Судьба человека"',
        "volume": 48,
        "emotion": "Страх",
        "topic": "Почему нужно сохранять память о героях прошлого?"
    },
]



def get_emotion_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="1. Радость", callback_data="Радость|emotion"))
    builder.add(InlineKeyboardButton(text="2. Грусть", callback_data="Грусть|emotion"))
    builder.add(InlineKeyboardButton(text="3. Страх", callback_data="Страх|emotion"))
    builder.add(InlineKeyboardButton(text="4. Гнев", callback_data="Гнев|emotion"))
    builder.adjust(2, 2)
    return builder.as_markup()


def get_volume_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="1. До 10 страниц", callback_data="10|volume"))
    builder.add(InlineKeyboardButton(text="2. До 30 страниц", callback_data="30|volume"))
    builder.add(InlineKeyboardButton(text="3. До 50 страниц", callback_data="50|volume"))
    builder.adjust(3)
    return builder.as_markup()


def get_restart_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="Начать поиск сначала", callback_data="restart|menu"))
    return builder.as_markup()


router = Router()



@router.message(CommandStart())
async def cmd_start(message: Message, bot: Bot):

    text = (
        "Привет! Как ты себя чувствуешь?\n\n"
        "Если ты чувствуешь радость, удовлетворение, душевный подъем - нажми **1**\n"
        "Если ты испытываешь грусть, тоску, печаль - нажми **2**\n"
        "Если ты ощущаешь тревогу, страх, беспокойство - нажми **3**\n"
        "Если ты переживаешь гнев, раздражение, возмущение - нажми **4**"
    )

    await message.answer(
        text,
        reply_markup=get_emotion_keyboard()
    )

    bot.data[message.from_user.id] = {}


@router.callback_query(F.data.endswith("|emotion"))
async def process_emotion_callback(callback_query: types.CallbackQuery, bot: Bot):

    await callback_query.answer()

    user_id = callback_query.from_user.id


    if user_id not in bot.data:
        bot.data[user_id] = {}

    emotion_key = callback_query.data.split("|")[0]

    bot.data[user_id]['emotion'] = emotion_key

    await callback_query.message.edit_text(
        "**Сколько страниц ты готов прочитать?**",
        reply_markup=get_volume_keyboard()
    )


@router.callback_query(F.data.endswith("|volume"))
async def process_volume_callback(callback_query: types.CallbackQuery, bot: Bot):

    await callback_query.answer()

    user_id = callback_query.from_user.id

    max_pages = int(callback_query.data.split("|")[0])

    user_data = bot.data.get(user_id, {})
    selected_emotion = user_data.get('emotion')

    if not selected_emotion:
        await callback_query.message.edit_text(
            "Произошла ошибка (данные сессии утеряны). Пожалуйста, начните поиск сначала.",
            reply_markup=get_restart_keyboard()
        )
        bot.data[user_id] = {}
        return


    suitable_works = [
        work for work in LITERATURE_DB
        if work["emotion"] == selected_emotion and work["volume"] <= max_pages
    ]

    if suitable_works:
        chosen_work = random.choice(suitable_works)

        title = chosen_work["title"]
        topic = chosen_work["topic"]

        result_text = (
            "Сегодня тебе понравится прочитать это произведение! После прочтения "
            "обязательно потренируся в написании сочинения на предложеную тему.\n\n"

            f"**{title}**\n"
            f"Объем: {chosen_work['volume']} страниц\n"
            f"Эмоциональный узел: {chosen_work['emotion']}\n"
            f"Тема для тренировки: _{topic}_"
        )
    else:
        result_text = (
            "Не нашел подходящего для тебя произведения. "
            "Попробуй изменить количество страниц на большее."
        )

    await callback_query.message.edit_text(
        result_text,
        reply_markup=get_restart_keyboard()
    )

    bot.data[user_id] = {}


@router.callback_query(F.data == "restart|menu")
async def process_restart_callback(callback_query: types.CallbackQuery, bot: Bot):

    await callback_query.answer()

    await cmd_start(callback_query.message, bot)



async def main():
    default_properties = DefaultBotProperties(parse_mode="Markdown")

    bot = Bot(token=TOKEN, default=default_properties)
    dp = Dispatcher()

    bot.data = {}

    dp.include_router(router)

    logging.info("Starting bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        if TOKEN == "bot_token":
            logging.error("Please replace 'YOUR_BOT_TOKEN' with your actual bot token.")
        else:
            asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Bot stopped by user")
    except Exception as e:
        logging.error(f"An error occurred: {e}")