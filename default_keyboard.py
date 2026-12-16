from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

MENYU, SAVAT, AKSIYA, ALOQA = "🍔 Menyu", "🛒 Savat", "🎁 Aksiya", "☎️ Aloqa"
BEKOR = "❌ Bekor qilish"
PROMOSIZ, IZOHSIZ, RASMSIZ = "⏭ Promo-kodsiz", "⏭ Izohsiz", "⏭ Rasmsiz"


def start_button():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=MENYU), KeyboardButton(text=SAVAT)],
            [KeyboardButton(text=AKSIYA), KeyboardButton(text=ALOQA)],
        ],
        resize_keyboard=True,
    )


def stop_button():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=BEKOR)]], resize_keyboard=True
    )


def kontakt_button():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Raqamimni yuborish", request_contact=True)],
            [KeyboardButton(text=BEKOR)],
        ],
        resize_keyboard=True,
    )


def lokatsiya_button():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📍 Lokatsiyani yuborish", request_location=True)],
            [KeyboardButton(text=BEKOR)],
        ],
        resize_keyboard=True,
    )


def skip_button(text: str):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=text)], [KeyboardButton(text=BEKOR)]],
        resize_keyboard=True,
    )
