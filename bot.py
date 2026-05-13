import telebot
import anthropic
import base64

TELEGRAM_TOKEN = "8712358804:AAGAri2lZ0bN9KLiDwFqzBy6QBa5AzSjzHU"
CLAUDE_API_KEY = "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"

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Привет! Я умный бот на Claude AI! Задай вопрос или отправь фото!")

@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    thinking = bot.reply_to(message, "🔍 Анализирую фото...")
    file_info = bot.get_file(message.photo[-1].file_id)
    downloaded = bot.download_file(file_info.file_path)
    image_data = base64.standard_b64encode(downloaded).decode("utf-8")
    caption = message.caption or "Что на этом фото? Опиши подробно."
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system="Отвечай без звёздочек, решёток и markdown. Только обычный текст.",
        messages=[{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": image_data}},
            {"type": "text", "text": caption}
        ]}]
    )
    bot.delete_message(message.chat.id, thinking.message_id)
    bot.reply_to(message, response.content[0].text)

@bot.message_handler(func=lambda message: True)
def handle(message):
    thinking = bot.reply_to(message, "💭 Думаю...")
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system="Отвечай без звёздочек, решёток и markdown. Только обычный текст.",
        messages=[{"role": "user", "content": message.text}]
    )
    bot.delete_message(message.chat.id, thinking.message_id)
    bot.reply_to(message, response.content[0].text)

bot.polling()