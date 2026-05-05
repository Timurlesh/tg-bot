import asyncio
import sqlite3

from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import Command

BOT_TOKEN = "8782143577:AAGW-Q2-UQQDT3cuWJvSUxhlg-WuE1v9Fcw"
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Подготовка базы данных
conn = sqlite3.connect("users.db")
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY)")
conn.commit()

def add_user(user_id):
    cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.commit()

def get_all_users():
    cursor.execute("SELECT user_id FROM users")
    return [row[0] for row in cursor.fetchall()]

###



@dp.message(Command("start"))
async def handle_start(message: Message):
    await message.answer('Добро пожаловать!')

@dp.message()
async def broadcast_handler(message: Message):
    add_user(message.from_user.id)
    
    all_users = get_all_users()
    sender_id = message.from_user.id
    prefix = 'user' + str(sender_id)[3] + str(str(sender_id))[len(str(sender_id))-1] + str(sender_id)[len(str(sender_id))-3]
    
    sended = False
    count = 0
    for user_id in all_users:
        if user_id != sender_id:
            try:
                if message.text:
                    if message.text[0] != '/':
                        await bot.send_message(
                            user_id, 
                            text=f"<blockquote>{prefix}</blockquote>{message.text}", parse_mode="HTML"
                        )
                        sended = True
                elif message.caption or (message.photo or message.video):
                    old_caption = message.caption if message.caption else ""
                    await message.copy_to(
                        chat_id=user_id,
                        caption=f"<blockquote>{prefix}</blockquote>{old_caption}", parse_mode="HTML"
                    )
                    sended = True
                else:
                    await message.copy_to(chat_id=user_id)
                    sended = True

                #await bot.send_message(user_id, f"<blockquote>{prefix}</blockquote> {message.text}", parse_mode="HTML")
                count += 1
                await asyncio.sleep(0.01)
            except Exception:
                pass
        
    if sended:
        await message.answer(f"✅ Сообщение переслано {count} пользователям.")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())