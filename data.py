# Menyu: kalit -> ma'lumot
MAH = {
    "klas": {"nom": "🍔 Klassik burger", "narx": 32000, "tur": "burger",
             "tavsif": "Mol go'shti, pishloq, pomidor va salat bargi."},
    "chiz": {"nom": "🧀 Chizburger", "narx": 36000, "tur": "burger",
             "tavsif": "Ikki qavat pishloq va maxsus sous."},
    "tov": {"nom": "🍗 Tovuqli burger", "narx": 30000, "tur": "burger",
            "tavsif": "Qarsildoq tovuq filesi va karam salati."},
    "fri": {"nom": "🍟 Kartoshka fri", "narx": 15000, "tur": "fri",
            "tavsif": "Tilla rang, ustiga tuz sepilgan."},
    "kola": {"nom": "🥤 Kola", "narx": 10000, "tur": "ichimlik",
             "tavsif": "0,5 litr, muzdek."},
}

PROMO = {"BURGER10": 10}   # kod -> chegirma %
YETKAZISH = 10000          # yetkazish narxi
KOMBO = 15                 # burger + fri + ichimlik chegirmasi (%)
MAX_SONI = 10              # bitta mahsulotdan ko'pi bilan
TUR_NOM = {"burger": "🍔 burger", "fri": "🍟 fri", "ichimlik": "🥤 ichimlik"}


def pul(n) -> str:
    return f"{round(n):,}".replace(",", " ")
