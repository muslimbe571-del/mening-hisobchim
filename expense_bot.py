import logging
import asyncio
import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.types import Message
from aiogram.filters import Command

API_TOKEN = "8363267835:AAFhU0rglejMGS1KUgIXVtiw4cUwmJjovpQ"

# Loglash
logging.basicConfig(level=logging.INFO)

# Bot va dispatcher
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# Harajatlarni vaqtinchalik saqlash
expenses = {}

# /start buyrug‘i
@dp.message(Command("start"))
async def start_cmd(message: Message):
    await message.answer("👋 Salom! Men sizning hisobchi botingizman.\n"
                         "Pul yozish uchun: `25000 oziq-ovqat`\n"
                         "Hisobot olish: /report")

# Foydalanuvchi summa va kategoriya kiritganda
@dp.message(lambda msg: msg.text and msg.text.split()[0].isdigit())
async def add_expense(message: Message):
    try:
        amount, category = message.text.split(maxsplit=1)
        amount = int(amount)
    except:
        await message.answer("❌ To‘g‘ri formatda yozing: `summa kategoriya` (masalan: `25000 oziq-ovqat`)")
        return

    user_id = message.from_user.id
    today = datetime.date.today()

    if user_id not in expenses:
        expenses[user_id] = {}

    if today not in expenses[user_id]:
        expenses[user_id][today] = []

    expenses[user_id][today].append((amount, category))
    await message.answer(f"✅ {amount} so‘m `{category}` uchun qo‘shildi.")

# Hisobot tayyorlovchi funksiya
def generate_report(user_id, start_date, end_date):
    total = 0
    report_lines = []

    if user_id not in expenses:
        return "❌ Harajatlar topilmadi."

    for day, exp_list in expenses[user_id].items():
        if start_date <= day <= end_date:
            for amount, category in exp_list:
                total += amount
                report_lines.append(f"{day}: {amount} so‘m - {category}")

    if not report_lines:
        return "❌ Ushbu davr uchun harajatlar yo‘q."

    return "\n".join(report_lines) + f"\n\n👉 Jami: {total} so‘m"

# /report buyrug‘i
@dp.message(Command("report"))
async def monthly_report(message: Message):
    today = datetime.date.today()
    first_day_last_month = (today.replace(day=1) - datetime.timedelta(days=1)).replace(day=1)
    last_day_last_month = today.replace(day=1) - datetime.timedelta(days=1)

    report = generate_report(message.from_user.id, first_day_last_month, last_day_last_month)
    await message.answer(f"📊 O‘tgan oy hisobot:\n\n{report}")

# Avtomatik kunlik/haftalik/oylik xabar yuborish
async def scheduler():
    while True:
        now = datetime.datetime.now()

        # Har kuni 21:30 da
        if now.hour == 21 and now.minute == 30:
            for user_id in expenses.keys():
                today = datetime.date.today()
                report = generate_report(user_id, today, today)
                await bot.send_message(user_id, f"📅 Bugungi harajatlar:\n\n{report}")
            await asyncio.sleep(60)

        await asyncio.sleep(10)

# Botni ishga tushirish
async def main():
    asyncio.create_task(scheduler())
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
