import asyncio
import os
from html import escape

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

TOKEN = os.getenv("BOT_TOKEN", "9168448392:AAEdfQVlI2k1ZSUX-uDltQjYQWoY7PHuH6I")
ADMIN_ID = int(os.getenv("ADMIN_ID", "6638140542"))  # ваш ID, узнать: команда /id

# Премиум-эмодзи работают, если у владельца бота есть Telegram Premium. Нет Premium: False
PREMIUM = True
EMOJI = {
    "bolt": ("⚡️", "5458746443571421160"),
    "deal": ("🤝", "5458872002645353776"),
    "fire": ("🔥", "5454182246250474905"),
    "card": ("💳", "5454134258580877567"),
    "plane": ("✈️", "5453942819003591387"),
}
# ID ваших премиум-цифр: отправьте их боту, он пришлёт ID. Пустые заменяются жирными цифрами
DIGITS = {"0": "", "1": "", "2": "", "5": ""}

LINE = "✦━━━━━━━━━━━━━━✦"
GUARANTEE = ["Выпавший билет отдаём вам", "Играем, пока не добьём гарант"]

# карта: (название, [(код, название, вынос в кк, цена, преимущества)])
MAPS = {
    "seal": ("🌅 Город тюленей", [
        ("std", "Сопровод", "15", 250, GUARANTEE),
        ("vip", "VIP сопровод", "20", 500, ["Фулл 6 сетап с мк вк", *GUARANTEE]),
    ]),
    "arctic": ("❄️ Арктическая База (продвинутый)", [
        ("std", "Сопровод", "15", 250, ["Баланс", "Вещи с оппонентов"]),
        ("vip", "VIP сопровод", "20", 400, ["Фулл 6 сетап с мк вк", "Баланс", "Шмот с оппонентов"]),
    ]),
}
UC = {60: 85, 120: 180, 240: 350, 325: 500, 360: 550, 660: 935, 1080: 1550}

dp = Dispatcher()


def custom(symbol, emoji_id):
    return f'<tg-emoji emoji-id="{emoji_id}">{symbol}</tg-emoji>'


def emoji(name):
    symbol, emoji_id = EMOJI[name]
    return custom(symbol, emoji_id) if PREMIUM else symbol


def number(digits):
    bold = "𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵"
    return "".join(
        custom(f"{d}\ufe0f\u20e3", DIGITS[d]) if PREMIUM and DIGITS.get(d) else bold[int(d)]
        for d in digits
    )


def button(text, data, icon, style=None):
    """style: primary (синяя), success (зелёная), danger (красная)."""
    if PREMIUM:
        return InlineKeyboardButton(text=text, callback_data=data, style=style,
                                    icon_custom_emoji_id=EMOJI[icon][1])
    return InlineKeyboardButton(text=f"{EMOJI[icon][0]} {text}", callback_data=data, style=style)


def keyboard(buttons):
    return InlineKeyboardMarkup(inline_keyboard=[[button(*item)] for item in buttons])


def header(title):
    return f"{LINE}\n{emoji('fire')} <b>{title}</b> {emoji('fire')}\n{LINE}"


def offer(name, loot, price, perks):
    crown = "👑 " if name.startswith("VIP") else ""
    perk_lines = "\n".join(f"  ▸ {perk}" for perk in perks)
    return (f"<blockquote>{crown}<b>{name}</b>\n"
            f"💰 Вынос: {number(loot)} <b>кк</b>\n{perk_lines}\n"
            f"{emoji('card')} <b>{price}₽</b></blockquote>")


def find_offer(map_code, code):
    title, offers = MAPS[map_code]
    return title, next(data for key, *data in offers if key == code)


def product(kind, code):
    """Название и цена товара для заказа."""
    if kind == "uc":
        return f"{code} UC", UC[int(code)]
    title, (name, _, price, _) = find_offer(kind, code)
    return f"{title}: {name}", price


def main_menu():
    text = (f"{header('𝗠𝗘𝗧𝗥𝗢 𝗦𝗛𝗢𝗣')}\n\n"
            f"{emoji('deal')} Сопровождение в Metro Royale\n"
            f"{emoji('card')} Пополнение 𝗨𝗖\n\n"
            f"{emoji('bolt')} <i>Выберите раздел:</i>")
    return text, keyboard([("Сопровождение", "escort", "deal", "primary"),
                           ("Купить UC", "uc", "card", "success")])


def escort_menu():
    text = header("Сейчас в выборе: СОПРОВОЖДЕНИЕ")
    buttons = []
    for map_code, (title, offers) in MAPS.items():
        text += f"\n\n{emoji('plane')} <b>{title}</b>"
        for code, name, loot, price, perks in offers:
            text += "\n" + offer(name, loot, price, perks)
            style = "success" if code == "vip" else "primary"
            label = f"{title.split(' (')[0]} · {name} · {price}₽"
            buttons.append((label, f"item:{map_code}:{code}", "bolt", style))
    return text, keyboard(buttons + [("Назад", "home", "plane", "danger")])


def uc_menu():
    text = f"{header('Сейчас в выборе: 𝗨𝗖')}\n\n<i>Нужно больше 1080 UC? Обговорим в лс.</i>"
    buttons = [(f"{amount} UC — {price}₽", f"item:uc:{amount}", "card", "primary")
               for amount, price in UC.items()]
    return text, keyboard(buttons + [("Назад", "home", "plane", "danger")])


def item_card(kind, code):
    if kind == "uc":
        name, price = product(kind, code)
        text = f"{header(name)}\n\n{emoji('card')} <b>Цена: {price}₽</b>"
        back = "uc"
    else:
        title, (name, loot, price, perks) = find_offer(kind, code)
        text = f"{header(name)}\n\n{emoji('plane')} <b>{title}</b>\n{offer(name, loot, price, perks)}"
        back = "escort"
    text += f"\n\n{emoji('bolt')} <i>Нажмите «Купить», и продавец напишет вам в лс.</i>"
    return text, keyboard([("Купить", f"buy:{kind}:{code}", "card", "success"),
                           ("Назад", back, "plane", "danger")])


def order_text(user, kind, code):
    name, price = product(kind, code)
    contact = f"@{user.username}" if user.username else "без юзернейма"
    return (f"🔔 Новый заказ\n{name} — {price}₽\n"
            f'Покупатель: <a href="tg://user?id={user.id}">{escape(user.full_name)}</a> '
            f"({contact}, ID {user.id})")


async def show(call, menu):
    text, markup = menu
    await call.message.edit_text(text, reply_markup=markup, parse_mode="HTML")
    await call.answer()


@dp.message(Command("start"))
async def start(message: Message):
    text, markup = main_menu()
    await message.answer(text, reply_markup=markup, parse_mode="HTML")


@dp.message(Command("id"))
async def show_id(message: Message):
    await message.answer(f"Ваш ID: {message.from_user.id}")


@dp.message(F.entities)
async def show_emoji_ids(message: Message):
    found = [f"{e.extract_from(message.text)} {e.custom_emoji_id}"
             for e in message.entities if e.type == "custom_emoji"]
    if found:
        await message.answer("\n".join(found))


@dp.callback_query(F.data == "home")
async def open_home(call: CallbackQuery):
    await show(call, main_menu())


@dp.callback_query(F.data == "escort")
async def open_escort(call: CallbackQuery):
    await show(call, escort_menu())


@dp.callback_query(F.data == "uc")
async def open_uc(call: CallbackQuery):
    await show(call, uc_menu())


@dp.callback_query(F.data.startswith("item:"))
async def open_item(call: CallbackQuery):
    await show(call, item_card(*call.data.split(":")[1:]))


@dp.callback_query(F.data.startswith("buy:"))
async def buy(call: CallbackQuery, bot: Bot):
    # без юзернейма продавец может не суметь написать покупателю
    if not call.from_user.username:
        await call.answer("Задайте имя пользователя в настройках Telegram и нажмите «Купить» ещё раз.",
                          show_alert=True)
        return
    _, kind, code = call.data.split(":")
    await bot.send_message(ADMIN_ID, order_text(call.from_user, kind, code), parse_mode="HTML")
    await call.answer("✅ Заявка отправлена! Продавец напишет вам в лс.", show_alert=True)


async def main():
    await dp.start_polling(Bot(TOKEN))


if __name__ == "__main__":
    asyncio.run(main())
