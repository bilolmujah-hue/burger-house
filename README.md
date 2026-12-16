# 🍔 Burger House boti

Savat (➕/➖), kombo chegirma, promo-kod, buyurtma (FSM), jonli yetkazish xabari va rasmli fikr qoldirish.

## Ishga tushirish

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # Mac/Linux: cp .env.example .env
# .env ichiga @BotFather bergan tokenni yozing
python main.py
```

## Fayllar

| Fayl | Vazifasi |
|---|---|
| `main.py` | handlerlar (bot mantig'i) |
| `data.py` | mahsulot / savol ma'lumotlari |
| `default_keyboard.py` | pastki (Reply) tugmalar |
| `inline_keyboard.py` | xabar ichidagi (Inline) tugmalar |
| `state/ariza.py` | FSM holatlari |

> Token kodga yozilmaydi — faqat `.env` faylida turadi (`.env` GitHub'ga chiqmaydi).
