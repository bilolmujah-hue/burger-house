import asyncio
import os
import re

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from dotenv import load_dotenv

import default_keyboard as dk
import inline_keyboard as ik
from data import KOMBO, MAH, MAX_SONI, PROMO, TUR_NOM, YETKAZISH, pul
from state.ariza import Buyurtma, Fikr

load_dotenv()
BOT_TOKEN = "8661307249:AAF4TeASW8PR5oygdo9eP_7xaJMy8h7gG6g"
dp = Dispatcher()

# Savat FSM'dan tashqarida saqlanadi: buyurtma bekor bo'lsa ham joyida turadi
SAVATLAR: dict[int, dict[str, int]] = {}
BUYURTMA_RAQAMI = [200]
FIKR_BERILGAN: set[int] = set()
ISMLAR: dict[int, str] = {}


def savat_ol(uid: int) -> dict:
    return SAVATLAR.setdefault(uid, {})


# ---------- hisob-kitob ----------
def hisob(savat: dict, promo_kod: str | None = None, yetkazish: bool = False):
    jami = sum(MAH[k]["narx"] * s for k, s in savat.items())
    turlar = {MAH[k]["tur"] for k in savat}
    kombo = {"burger", "fri", "ichimlik"} <= turlar
    kombo_sum = round(jami * KOMBO / 100) if kombo else 0
    qolgan = jami - kombo_sum
    foiz = PROMO.get(promo_kod or "", 0)
    promo_sum = round(qolgan * foiz / 100)
    yet = YETKAZISH if yetkazish else 0
    return {"jami": jami, "kombo": kombo, "kombo_sum": kombo_sum, "foiz": foiz,
            "promo_sum": promo_sum, "yet": yet, "oxirgi": qolgan - promo_sum + yet,
            "yoq": [t for t in ("burger", "fri", "ichimlik") if t not in turlar]}


def savat_matn(savat: dict) -> str:
    if not savat:
        return "🛒 Savat bo'sh.\n«🍔 Menyu» dan tanlang."
    h = hisob(savat)
    qator = [f"{MAH[k]['nom']} × {s} = {pul(MAH[k]['narx'] * s)}" for k, s in savat.items()]
    matn = "🛒 Savatingiz:\n" + "\n".join(qator) + "\n"
    if h["kombo"]:
        matn += f"\n🎁 Kombo chegirmasi −{KOMBO}%: −{pul(h['kombo_sum'])}"
    elif len(h["yoq"]) < 3:
        yoq = " va ".join(TUR_NOM[t] for t in h["yoq"])
        matn += f"\n💡 Yana {yoq} qo'shsangiz — kombo, −{KOMBO}%!"
    return matn + f"\n💰 Jami: {pul(h['jami'] - h['kombo_sum'])} so'm"


def karta_matn(k: str, soni: int) -> str:
    m = MAH[k]
    return f"{m['nom']}\n💰 {pul(m['narx'])} so'm\n{m['tavsif']}\n\n🛒 Savatda: {soni} ta"


def chek_matn(savat: dict, x: dict) -> str:
    yet = "yetkazish" in x["turi"]
    h = hisob(savat, x.get("promo"), yet)
    qator = [f"{MAH[k]['nom']} × {s} = {pul(MAH[k]['narx'] * s)}" for k, s in savat.items()]
    t = "🧾 Buyurtmangiz:\n" + "\n".join(qator)
    if h["kombo"]:
        t += f"\n🎁 Kombo −{KOMBO}%: −{pul(h['kombo_sum'])}"
    if h["foiz"]:
        t += f"\n🎟 {x['promo']} −{h['foiz']}%: −{pul(h['promo_sum'])}"
    if yet:
        t += f"\n🛵 Yetkazish: +{pul(h['yet'])}"
    t += f"\n💰 Jami: {pul(h['oxirgi'])} so'm\n\n👤 {x['ism']} · 📞 {x['telefon']}\n"
    t += f"📍 {x['manzil']}" if yet else "🏃 Olib ketish: Burger House, Chilonzor"
    return t + "\n\nHammasi to'g'rimi?"


# ---------- /start, /bekor ----------
@dp.message(Command("start"))
async def start_command(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Salom! 🍔\n«Burger House» ga xush kelibsiz.\n"
        "Menyudan tanlang, savatni to'ldiring — qolganini biz qilamiz!",
        reply_markup=dk.start_button())


@dp.message(Command("bekor"))
@dp.message(F.text == dk.BEKOR)
async def bekor(message: types.Message, state: FSMContext):
    holat = await state.get_state()
    if holat is None:
        await message.answer("🤷 Bekor qiladigan narsa yo'q.", reply_markup=dk.start_button())
        return
    await state.clear()
    matn = ("❌ Fikr qoldirish bekor qilindi." if holat.startswith("Fikr")
            else "❌ Buyurtma bekor qilindi. Savatingiz joyida turibdi 🛒")
    await message.answer(matn, reply_markup=dk.start_button())


# ---------- asosiy menyu (holat yo'q) ----------
@dp.message(F.text == dk.MENYU, StateFilter(None))
async def menyu(message: types.Message):
    await message.answer("🍔 Nima buyurtma qilamiz?", reply_markup=ik.menyu_kb())


@dp.message(F.text == dk.SAVAT, StateFilter(None))
async def savat(message: types.Message):
    s = savat_ol(message.from_user.id)
    await message.answer(savat_matn(s), reply_markup=ik.savat_kb(s))


@dp.message(F.text == dk.AKSIYA, StateFilter(None))
async def aksiya(message: types.Message):
    await message.answer("🎁 Bugungi aksiya!\nSovg'ani ochib, promo-kodni oling 👇",
                         reply_markup=ik.sovga_kb())


@dp.message(F.text == dk.ALOQA, StateFilter(None))
async def aloqa(message: types.Message):
    await message.answer("☎️ Burger House\n🕙 Har kuni 10:00 – 23:00\n📍 Toshkent, Chilonzor",
                         reply_markup=ik.aloqa_kb())


# ---------- inline: menyu, karta, savat ----------
@dp.callback_query(F.data == "sovga")
async def sovga(call: types.CallbackQuery):
    await call.answer("🎉 Promo-kod: BURGER10\nBuyurtma paytida yozsangiz −10% chegirma!",
                      show_alert=True)


@dp.callback_query(F.data == "menyu")
async def menyu_qaytish(call: types.CallbackQuery):
    await call.message.delete()
    await call.message.answer("🍔 Nima buyurtma qilamiz?", reply_markup=ik.menyu_kb())
    await call.answer()


@dp.callback_query(F.data.startswith("m_"))
async def karta_och(call: types.CallbackQuery):
    k = call.data[2:]
    s = savat_ol(call.from_user.id)
    await call.message.delete()
    await call.message.answer(karta_matn(k, s.get(k, 0)), reply_markup=ik.karta_kb(k, s.get(k, 0)))
    await call.answer()


@dp.callback_query(F.data.regexp(r"^[pn]_"))
async def karta_soni(call: types.CallbackQuery):
    amal, k = call.data.split("_")
    s = savat_ol(call.from_user.id)
    if amal == "n" and not s.get(k):
        await call.answer("🤷 Savatda yo'q")
        return
    if amal == "p" and s.get(k, 0) >= MAX_SONI:
        await call.answer(f"❗ Ko'pi bilan {MAX_SONI} ta")
        return
    s[k] = s.get(k, 0) + (1 if amal == "p" else -1)
    if s[k] <= 0:
        del s[k]
    await call.message.edit_text(karta_matn(k, s.get(k, 0)), reply_markup=ik.karta_kb(k, s.get(k, 0)))
    await call.answer(("🛒 +1 " if amal == "p" else "➖ ") + MAH[k]["nom"])


@dp.callback_query(F.data.startswith("c_"))
async def karta_son_bosildi(call: types.CallbackQuery):
    k = call.data[2:]
    await call.answer(f"🛒 Savatda: {savat_ol(call.from_user.id).get(k, 0)} ta")


@dp.callback_query(F.data == "savatga")
async def savatga(call: types.CallbackQuery):
    s = savat_ol(call.from_user.id)
    await call.message.answer(savat_matn(s), reply_markup=ik.savat_kb(s))
    await call.answer()


@dp.callback_query(F.data.regexp(r"^s[pn]_"))
async def savat_soni(call: types.CallbackQuery):
    amal, k = call.data.split("_")
    s = savat_ol(call.from_user.id)
    if k not in s:
        await call.answer("⌛ Bu tugma eskirgan")
        return
    if amal == "sp" and s[k] >= MAX_SONI:
        await call.answer(f"❗ Ko'pi bilan {MAX_SONI} ta")
        return
    s[k] += 1 if amal == "sp" else -1
    if s[k] <= 0:
        del s[k]
    await call.message.edit_text(savat_matn(s), reply_markup=ik.savat_kb(s))
    await call.answer()


@dp.callback_query(F.data.startswith("si_"))
async def savat_son_bosildi(call: types.CallbackQuery):
    k = call.data[3:]
    await call.answer(f"{MAH[k]['nom']}: {savat_ol(call.from_user.id).get(k, 0)} ta")


@dp.callback_query(F.data == "tozala")
async def tozala(call: types.CallbackQuery):
    SAVATLAR[call.from_user.id] = {}
    await call.message.edit_text(savat_matn({}), reply_markup=ik.savat_kb({}))
    await call.answer("🗑 Savat tozalandi")


# ---------- buyurtma (FSM) ----------
@dp.callback_query(F.data == "rasmiy")
async def rasmiy(call: types.CallbackQuery, state: FSMContext):
    if not savat_ol(call.from_user.id):
        await call.answer("🛒 Savat bo'sh")
        return
    await state.clear()
    await call.message.answer("👤 Ismingiz?", reply_markup=dk.stop_button())
    await state.set_state(Buyurtma.ism)
    await call.answer()


@dp.message(StateFilter(Buyurtma.ism))
async def ism_ol(message: types.Message, state: FSMContext):
    t = (message.text or "").strip()
    if not 2 <= len(t) <= 20 or re.search(r"\d", t):
        await message.answer("❗ Ismni harflar bilan yozing (2 – 20 ta, raqamsiz).")
        return
    await state.update_data(ism=t)
    await message.answer("📞 Telefon raqamingiz?\n«📱 Raqamimni yuborish» ni bosing yoki +998 bilan yozing.",
                         reply_markup=dk.kontakt_button())
    await state.set_state(Buyurtma.telefon)


@dp.message(StateFilter(Buyurtma.telefon))
async def telefon_ol(message: types.Message, state: FSMContext):
    tel = message.contact.phone_number if message.contact else (message.text or "")
    if message.contact and not tel.startswith("+"):
        tel = "+" + tel
    if not re.fullmatch(r"\+998\d{9}", tel):
        await message.answer("❗ Raqam +998 bilan boshlansin (masalan +998901234567) "
                             "yoki «📱 Raqamimni yuborish» ni bosing.")
        return
    await state.update_data(telefon=tel)
    await message.answer("🚚 Qanday olasiz?", reply_markup=ik.tur_kb())
    await state.set_state(Buyurtma.turi)


@dp.message(StateFilter(Buyurtma.turi, Buyurtma.tasdiq, Fikr.baho))
async def inline_kutilyapti(message: types.Message):
    await message.answer("👆 Yuqoridagi tugmalardan birini bosing.")


@dp.callback_query(F.data.startswith("tur_"))
async def tur_tanlash(call: types.CallbackQuery, state: FSMContext):
    if await state.get_state() != Buyurtma.turi.state:
        await call.answer("⌛ Bu tugma eskirgan")
        return
    await call.message.edit_reply_markup(reply_markup=None)
    if call.data == "tur_yet":
        await state.update_data(turi="🛵 yetkazish")
        await call.message.answer("📍 Manzilingizni yozing yoki «📍 Lokatsiyani yuborish» ni bosing.",
                                  reply_markup=dk.lokatsiya_button())
        await state.set_state(Buyurtma.manzil)
    else:
        await state.update_data(turi="🏃 olib ketish", manzil="—")
        await promo_sora(call.message, state)
    await call.answer()


@dp.message(StateFilter(Buyurtma.manzil))
async def manzil_ol(message: types.Message, state: FSMContext):
    if message.location:
        manzil = f"Lokatsiya: {message.location.latitude:.5f}, {message.location.longitude:.5f}"
    elif message.text and len(message.text.strip()) >= 5:
        manzil = message.text.strip()
    else:
        await message.answer("❗ Manzilni to'liqroq yozing (kamida 5 ta harf) "
                             "yoki «📍 Lokatsiyani yuborish» ni bosing.")
        return
    await state.update_data(manzil=manzil)
    await promo_sora(message, state)


async def promo_sora(message: types.Message, state: FSMContext):
    await message.answer("🎟 Promo-kodingiz bormi? Yozing yoki «⏭ Promo-kodsiz» ni bosing.",
                         reply_markup=dk.skip_button(dk.PROMOSIZ))
    await state.set_state(Buyurtma.promo)


@dp.message(StateFilter(Buyurtma.promo))
async def promo_ol(message: types.Message, state: FSMContext):
    t = (message.text or "").strip()
    if t == dk.PROMOSIZ:
        await state.update_data(promo=None)
    else:
        kod = t.upper()
        if kod not in PROMO:
            await message.answer("❗ Bunday promo-kod yo'q. Qaytadan yozing yoki «⏭ Promo-kodsiz» ni bosing.\n"
                                 "(Kodni «🎁 Aksiya» bo'limidan olish mumkin)")
            return
        await state.update_data(promo=kod)
        await message.answer(f"🎉 Promo-kod qabul qilindi: −{PROMO[kod]}%")
    data = await state.get_data()
    await message.answer(chek_matn(savat_ol(message.from_user.id), data), reply_markup=ik.tasdiq_kb())
    await state.set_state(Buyurtma.tasdiq)


@dp.callback_query(F.data.startswith("tasdiq_"))
async def tasdiq(call: types.CallbackQuery, state: FSMContext):
    if await state.get_state() != Buyurtma.tasdiq.state:
        await call.answer("⌛ Bu tugma eskirgan")
        return
    await call.message.edit_reply_markup(reply_markup=None)
    uid = call.from_user.id
    if call.data == "tasdiq_savat":
        await state.clear()
        s = savat_ol(uid)
        await call.message.answer(savat_matn(s), reply_markup=ik.savat_kb(s))
        await call.message.answer("Savat joyida 👆", reply_markup=dk.start_button())
        await call.answer()
        return
    data = await state.get_data()
    BUYURTMA_RAQAMI[0] += 1
    no = BUYURTMA_RAQAMI[0]
    yet = "yetkazish" in data["turi"]
    ISMLAR[no] = data["ism"]
    await call.message.answer(
        f"✅ Buyurtma № {no} qabul qilindi!\n" +
        ("🛵 Kuryer yo'lini shu yerda ko'rsatib boramiz." if yet
         else "👨‍🍳 Tayyor bo'lganda shu yerda xabar beramiz."),
        reply_markup=dk.start_button())
    SAVATLAR[uid] = {}
    await state.clear()
    await call.answer()
    asyncio.create_task(kuzat(call.message.chat.id, no, yet))


async def kuzat(chat_id: int, no: int, yet: bool):
    """Fon vazifa: bitta xabar o'zi yangilanib boradi (asyncio.sleep + edit_text)."""
    bosh = f"🚚 Buyurtma № {no}\n"
    await asyncio.sleep(1)
    xabar = await BOT_TOKEN.send_message(chat_id, bosh + "👨‍🍳 Tayyorlanmoqda…\n▰▱▱▱▱")
    yol = lambda n: "🍔" + "·" * n + "🛵" + "·" * (6 - n) + "🏠"
    if yet:
        qadam = [bosh + "👨‍🍳 Tayyorlanmoqda…\n▰▰▱▱▱", bosh + "📦 Qadoqlandi, kuryerga berildi\n▰▰▰▱▱"]
        qadam += [bosh + f"🛵 Kuryer yo'lda\n{yol(i)}\n▰▰▰▰▱" for i in range(7)]
        qadam.append(bosh + "🎉 Yetkazildi! Yoqimli ishtaha!\n🍔·······🏠✅\n▰▰▰▰▰")
    else:
        qadam = [bosh + "👨‍🍳 Tayyorlanmoqda…\n▰▰▱▱▱", bosh + "👨‍🍳 Tayyorlanmoqda…\n▰▰▰▱▱",
                 bosh + "📦 Qadoqlanmoqda…\n▰▰▰▰▱", bosh + "✅ Tayyor! Olib ketishingiz mumkin 🏃\n▰▰▰▰▰"]
    for i, matn in enumerate(qadam):
        await asyncio.sleep(1.5)
        oxirgi = i == len(qadam) - 1
        await xabar.edit_text(matn, reply_markup=ik.fikr_kb(no) if oxirgi else None)


# ---------- fikr qoldirish ----------
@dp.callback_query(F.data.startswith("fikr_"))
async def fikr_boshla(call: types.CallbackQuery, state: FSMContext):
    no = int(call.data[5:])
    if no in FIKR_BERILGAN:
        await call.answer("🙏 Bu buyurtmaga fikr qoldirgansiz")
        return
    await state.clear()
    await state.update_data(no=no)
    await call.message.answer(f"⭐ Buyurtma № {no} ni baholang:", reply_markup=ik.baho_kb())
    await state.set_state(Fikr.baho)
    await call.answer()


@dp.callback_query(F.data.startswith("baho_"))
async def baho_ol(call: types.CallbackQuery, state: FSMContext):
    if await state.get_state() != Fikr.baho.state:
        await call.answer("⌛ Bu tugma eskirgan")
        return
    n = int(call.data[5:])
    data = await state.get_data()
    await state.update_data(baho="⭐" * n)
    await call.message.edit_text(f"⭐ Buyurtma № {data['no']}\nBahoyingiz: {'⭐' * n}")
    await call.message.answer("✍️ Bir-ikki og'iz fikr yozing (100 belgigacha) yoki «⏭ Izohsiz» ni bosing.",
                              reply_markup=dk.skip_button(dk.IZOHSIZ))
    await state.set_state(Fikr.izoh)
    await call.answer()


@dp.message(StateFilter(Fikr.izoh))
async def izoh_ol(message: types.Message, state: FSMContext):
    t = (message.text or "").strip()
    if not t:
        await message.answer("❗ Fikringizni matn bilan yozing yoki «⏭ Izohsiz» ni bosing.")
        return
    if len(t) > 100:
        await message.answer("❗ Fikr 100 ta belgidan oshmasin.")
        return
    await state.update_data(izoh=None if t == dk.IZOHSIZ else t)
    await message.answer("📸 Taomingiz rasmini yuboring yoki «⏭ Rasmsiz» ni bosing.",
                         reply_markup=dk.skip_button(dk.RASMSIZ))
    await state.set_state(Fikr.rasm)


@dp.message(StateFilter(Fikr.rasm))
async def rasm_ol(message: types.Message, state: FSMContext):
    if not message.photo and message.text != dk.RASMSIZ:
        await message.answer("❗ Rasm yuboring yoki «⏭ Rasmsiz» ni bosing.")
        return
    data = await state.get_data()
    FIKR_BERILGAN.add(data["no"])
    matn = "📢 Fikringiz kanalimizga shunday chiqadi:\n\n" + data["baho"] + "\n"
    if data.get("izoh"):
        matn += f"«{data['izoh']}»\n"
    matn += f"— {ISMLAR.get(data['no'], 'Mijoz')}, buyurtma № {data['no']}"
    if message.photo:
        await message.answer_photo(message.photo[-1].file_id, caption=matn,
                                   reply_markup=dk.start_button())
    else:
        await message.answer(matn, reply_markup=dk.start_button())
    await state.clear()


# ---------- tushunarsiz xabar ----------
@dp.message(StateFilter(None))
async def boshqa(message: types.Message):
    await message.answer("🤔 Tushunmadim. Pastdagi menyudan foydalaning 👇",
                         reply_markup=dk.start_button())


async def main():
    print("🍔 Burger House boti ishga tushdi!")
    await dp.start_polling(BOT_TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
