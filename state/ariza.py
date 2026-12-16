from aiogram.fsm.state import StatesGroup, State


class Buyurtma(StatesGroup):
    ism = State()
    telefon = State()
    turi = State()
    manzil = State()
    promo = State()
    tasdiq = State()


class Fikr(StatesGroup):
    baho = State()
    izoh = State()
    rasm = State()
