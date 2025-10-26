# from dotenv import load_dotenv
# import os
# from aiogram import Bot, Dispatcher, types
# from aiogram.utils import executor
# import logging
# import openai
# import asyncio

# # Load environment variables
# load_dotenv()
# openai.api_key = os.getenv("OPENAI_API_KEY")
# telegram_token = os.getenv("Telegram_bot_toker")

# if telegram_token is None or openai.api_key is None:
#     raise ValueError("Telegram token or OpenAI API key not found in .env!")

# # Logging
# logging.basicConfig(level=logging.INFO)

# # Class to store chat history
# class Reference:
#     def __init__(self) -> None:
#         self.reference = ""

# reference = Reference()
# model_name = "gpt-3.5-turbo"

# # Initialize bot and dispatcher
# bot = Bot(token=telegram_token)
# dp = Dispatcher(bot)

# # Command to clear chat history
# @dp.message_handler(commands=['clear'])
# async def clear(message: types.Message):
#     reference.reference = ""
#     await message.reply("Chat history cleared!")

# # Start/help command
# @dp.message_handler(commands=['start', 'help'])
# async def start_help(message: types.Message):
#     await message.reply("Hi there! I am your AI assistant. How can I help you today?")

# # Chat handler
# @dp.message_handler()
# async def chat_response(message: types.Message):
#     global reference

#     # Limit chat history to last 3 exchanges
#     history_lines = reference.reference.split("\n")[-6:]  # last 3 exchanges
#     messages_content = "\n".join(history_lines) + f"\nUser: {message.text}"

#     try:
#         # Run blocking OpenAI call in executor to avoid freezing event loop
#         response = await asyncio.get_event_loop().run_in_executor(
#             None,
#             lambda: openai.chat.completions.create(
#                 model=model_name,
#                 messages=[
#                     {"role": "system", "content": "You are a helpful assistant."},
#                     {"role": "user", "content": messages_content}
#                 ],
#                 temperature=0.7,
#                 max_tokens=150
#             )
#         )
#         response_text = response.choices[0].message.content

#         # Update chat history
#         reference.reference += f"\nUser: {message.text}\nAI: {response_text}"

#     except Exception as e:
#         logging.error(f"OpenAI request failed: {e}")
#         response_text = "Sorry, I couldn't reach OpenAI. Please try again later."

#     # Send response to user
#     try:
#         await bot.send_message(chat_id=message.chat.id, text=response_text)
#     except Exception as e:
#         logging.error(f"Failed to send message: {e}")

# # Start polling
# if __name__ == '__main__':
#     executor.start_polling(dp, skip_updates=True)

from dotenv import load_dotenv
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import logging
import google.generativeai as genai
import asyncio

# Load environment variables
load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")
telegram_token = os.getenv("Telegram_bot_toker")

if telegram_token is None or gemini_api_key is None:
    raise ValueError("Telegram token or Gemini API key not found in .env!")

# Configure Gemini
genai.configure(api_key=gemini_api_key)
model = genai.GenerativeModel("gemini-2.5-flash")

# Logging
logging.basicConfig(level=logging.INFO)

# Class to store chat history
class Reference:
    def __init__(self):
        self.reference = ""

reference = Reference()

# Initialize bot and dispatcher
bot = Bot(token=telegram_token)
dp = Dispatcher()  # aiogram 3.x: no arguments

# Start command
@dp.message(Command(commands=["start"]))
async def start_command(message: types.Message):
    await message.answer("Hi there! I am your Gemini AI assistant. How can I help you today?")

# Help command
@dp.message(Command(commands=["help"]))
async def help_command(message: types.Message):
    await message.answer("Hi there! I am your Gemini AI assistant. You can send me any message and I will respond. Use /clear to reset chat history.")

# Clear chat history
@dp.message(Command(commands=["clear"]))
async def clear_command(message: types.Message):
    reference.reference = ""
    await message.answer("Chat history cleared!")

# Chat handler
@dp.message()
async def chat_response(message: types.Message):
    global reference

    # Limit chat history to last 3 exchanges
    history_lines = reference.reference.split("\n")[-6:]
    messages_content = "\n".join(history_lines) + f"\nUser: {message.text}"

    try:
        # Gemini API call
        response = model.generate_content(messages_content)
        response_text = response.text.strip()

        # Update chat history
        reference.reference += f"\nUser: {message.text}\nAI: {response_text}"

    except Exception as e:
        logging.error(f"Gemini request failed: {e}")
        response_text = "Sorry, I couldn't reach Gemini API. Please try again later."

    await message.answer(response_text)

# Start bot
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
