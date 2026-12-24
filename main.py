import asyncio
import os
from html import escape

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

TOKEN = os.getenv("BOT_TOKEN", "9168448392:AAEdfQVlI2k1ZSUX-uDltQjYQWoY7PHuH6I")
ADMIN_ID = int(os.getenv("ADMIN_ID", "6638140542"))  # ваш ID, узнать: команда /id

LINE = "🔥─────── ⊹⊱•••《 ✮ 》•••⊰⊹ ───────🔥"
CARRY = "Вынос: 🤍🤍кк\nПреимущества: "

# раздел: (название, {код товара: (название, цена, описание)})
SHOP = {
    "seal": ("Город тюленей 🌅", {
        "std": ("Сопровод", 250, CARRY + "при выбивании билета отдаем вам, играем пока не добьем гарант"),
        "vip": ("Вип сопровод", 500, CARRY + "выдаем фулл 6 сетап с мк вк, при выбивании билета отдаем вам, "
                                            "играем пока не добьем гарант"),
    }),
    "arctic": ("Арктическая База (продвинутый)", {
        "std": ("Сопровод", 250, CARRY + "баланс + вещи с оппонентов"),
        "vip": ("Вип сопровод", 400, CARRY + "выдаем вам фулл 6 сетап с мк вк, баланс, шмот с оппонентов"),
    }),
    "uc": ("UC 💰 (игровая валюта)", {
        str(amount): (f"{amount} UC", price, "Игровая валюта. Более 1080 UC — обговорим в лс.")
        for amount, price in [(60, 85), (120, 180), (240, 350), (325, 500),
                              (360, 550), (660, 935), (1080, 1550)]
    }),
}

dp = Dispatcher()


def keyboard(buttons):
    """buttons: список пар (текст, callback_data), по кнопке в ряд."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=text, callback_data=data)] for text, data in buttons
    ])


def main_menu():
    text = f"{LINE}\nМетрошоп. Выберите раздел:\n{LINE}"
    return text, keyboard([(title, f"cat:{cat}") for cat, (title, _) in SHOP.items()])


def category_menu(cat):
    title, items = SHOP[cat]
    buttons = [(f"{name} — {price}₽", f"item:{cat}:{code}") for code, (name, price, _) in items.items()]
    return f"{LINE}\n{title}", keyboard(buttons + [("⬅️ Назад", "home")])


def item_card(cat, code):
    title, items = SHOP[cat]
    name, price, info = items[code]
    text = f"{title}\n\n{name}\n{info}\nЦена: {price}₽"
    return text, keyboard([("🛒 Купить", f"buy:{cat}:{code}"), ("⬅️ Назад", f"cat:{cat}")])


def order_text(user, cat, code):
    title, items = SHOP[cat]
    name, price, _ = items[code]
    contact = f"@{user.username}" if user.username else "без юзернейма"
    return (f"🔔 Новый заказ\n{title}: {name} — {price}₽\n"
            f'Покупатель: <a href="tg://user?id={user.id}">{escape(user.full_name)}</a> '
            f"({contact}, ID {user.id})")


@dp.message(Command("start"))
async def start(message: Message):
    text, markup = main_menu()
    await message.answer(text, reply_markup=markup)


@dp.message(Command("id"))
async def show_id(message: Message):
    await message.answer(f"Ваш ID: {message.from_user.id}")


@dp.callback_query(F.data == "home")
async def open_home(call: CallbackQuery):
    text, markup = main_menu()
    await call.message.edit_text(text, reply_markup=markup)
    await call.answer()


@dp.callback_query(F.data.startswith("cat:"))
async def open_category(call: CallbackQuery):
    text, markup = category_menu(call.data.split(":")[1])
    await call.message.edit_text(text, reply_markup=markup)
    await call.answer()


@dp.callback_query(F.data.startswith("item:"))
async def open_item(call: CallbackQuery):
    text, markup = item_card(*call.data.split(":")[1:])
    await call.message.edit_text(text, reply_markup=markup)
    await call.answer()


@dp.callback_query(F.data.startswith("buy:"))
async def buy(call: CallbackQuery, bot: Bot):
    # без юзернейма продавец может не суметь написать покупателю
    if not call.from_user.username:
        await call.answer("Задайте имя пользователя в настройках Telegram и нажмите «Купить» ещё раз.",
                          show_alert=True)
        return
    _, cat, code = call.data.split(":")
    await bot.send_message(ADMIN_ID, order_text(call.from_user, cat, code), parse_mode="HTML")
    await call.answer("✅ Заявка отправлена! Продавец напишет вам в лс.", show_alert=True)


async def main():
    await dp.start_polling(Bot(TOKEN))


if __name__ == "__main__":
    asyncio.run(main())
