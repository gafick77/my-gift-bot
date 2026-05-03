import os
import io
import asyncio
from pyrogram import Client, filters
from pyrogram.errors import FloodWait

# Данные берем из переменных окружения (для безопасности на хостинге)
API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Создаем клиента (бота)
app = Client("gift_collector", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

@app.on_message(filters.command("start"))
async def start(client, message):
    greeting = (
        "?? **Я — Твой Детектор Щедрости!**\n\n"
        "Пока другие гадают, я сканирую профили и вычисляю всех дарителей. "
        "Пришли мне юзернейм (например, @durov), и я выдам тебе список тех, "
        "кто завалил его подарками. Отфильтрую лишнее и оставлю только суть!"
    )
    await message.reply_text(greeting)

@app.on_message(filters.text & filters.private)
async def collect_gifts(client, message):
    target = message.text.strip().replace("@", "")
    wait_msg = await message.reply_text("?? Шерстим профиль, ищем заначки...")

    try:
        senders = []
        # Получаем подарки через клиентский метод
        async for gift in client.get_user_gifts(target):
            if gift.sender_id:
                try:
                    sender = await client.get_users(gift.sender_id)
                    name = f"@{sender.username}" if sender.username else f"{sender.first_name} (ID: {sender.id})"
                    senders.append(name)
                except:
                    continue

        if not senders:
            await wait_msg.edit_text("Лоху нихуя ни дарили")
            return

        # Убираем дубликаты
        unique_senders = sorted(list(set(senders)))
        
        # Формируем текст
        result_text = "?? **Список дарителей:**\n\n" + "\n".join(unique_senders)
        
        # Формируем файл
        file_io = io.BytesIO("\n".join(unique_senders).encode())
        file_io.name = f"gifts_for_{target}.txt"

        await wait_msg.delete()
        
        # Отправляем файл и текст
        await message.reply_document(file_io, caption=f"? Найдено уникальных дарителей: {len(unique_senders)}")
        
        if len(result_text) < 4000:
            await message.reply_text(result_text)

    except Exception as e:
        await wait_msg.edit_text(f"? Произошла ошибка. Проверь правильность ника.\n`{e}`")

if __name__ == "__main__":
    app.run()