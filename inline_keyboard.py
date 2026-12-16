from aiogram.types import InlineKeyboardButton as B, InlineKeyboardMarkup as M

from data import MAH


def menyu_kb():
    k = list(MAH)
    rows = [[B(text=MAH[k[i]]["nom"], callback_data=f"m_{k[i]}")
             for i in range(j, min(j + 2, len(k)))] for j in range(0, len(k), 2)]
    return M(inline_keyboard=rows)


def karta_kb(k: str, soni: int):
    return M(inline_keyboard=[
        [B(text="➖", callback_data=f"n_{k}"),
         B(text=f"{soni} ta", callback_data=f"c_{k}"),
         B(text="➕", callback_data=f"p_{k}")],
        [B(text="🛒 Savatni ko'rish", callback_data="savatga")],
        [B(text="🔙 Menyu", callback_data="menyu")],
    ])


def savat_kb(savat: dict):
    if not savat:
        return M(inline_keyboard=[[B(text="🍔 Menyuni ochish", callback_data="menyu")]])
    rows = [[B(text="➖", callback_data=f"sn_{k}"),
             B(text=f"{k and MAH[k]['nom'].split()[0]} {v} ta", callback_data=f"si_{k}"),
             B(text="➕", callback_data=f"sp_{k}")] for k, v in savat.items()]
    rows.append([B(text="🗑 Tozalash", callback_data="tozala"),
                 B(text="✅ Rasmiylashtirish", callback_data="rasmiy")])
    return M(inline_keyboard=rows)


def sovga_kb():
    return M(inline_keyboard=[[B(text="🎁 Sovg'ani ochish", callback_data="sovga")]])


def aloqa_kb():
    return M(inline_keyboard=[[
        B(text="📍 Manzil (xarita)", url="https://maps.google.com/?q=Burger+House"),
        B(text="💬 Operator", url="https://t.me/burger_house_admin"),
    ]])


def tur_kb():
    return M(inline_keyboard=[
        [B(text="🛵 Yetkazib berish (+10 000)", callback_data="tur_yet")],
        [B(text="🏃 Olib ketaman", callback_data="tur_olib")],
    ])


def tasdiq_kb():
    return M(inline_keyboard=[
        [B(text="✅ Tasdiqlash", callback_data="tasdiq_ok")],
        [B(text="✏️ Savatni o'zgartirish", callback_data="tasdiq_savat")],
    ])


def fikr_kb(no: int):
    return M(inline_keyboard=[[B(text="⭐ Fikr qoldirish", callback_data=f"fikr_{no}")]])


def baho_kb():
    return M(inline_keyboard=[[B(text=f"{n}⭐", callback_data=f"baho_{n}") for n in range(1, 6)]])
