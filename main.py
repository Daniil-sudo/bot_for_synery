import nltk
import requests
from nltk.stem.snowball import SnowballStemmer
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# ---- СКАЧИВАЕМ ТОКЕНИЗАТОР ----
nltk.download('punkt')

# ---- НАСТРОЙКИ ----
TELEGRAM_TOKEN = "токен для бота"
WEATHER_API_KEY = "ВСТАВЬ_СВОЙ_OPENWEATHER_КЛЮЧ"

stemmer = SnowballStemmer("russian")

# ---- КЛЮЧЕВЫЕ СЛОВА ----
responses = {
    "привет": "Привет! Чем могу помочь?",
    "пока": "До встречи!"
}

weather_keywords = ["погода", "температура", "прогноз"]


# ---- ПОГОДА ЧЕРЕЗ API ----
def get_weather(city="Moscow"):
    url = (
        f"48516e82c425db9100f01b6366100c00"
        f"q={city}&appid={WEATHER_API_KEY}&units=metric&lang=ru"
    )

    data = requests.get(url).json()

    if data.get("cod") != 200:
        return "Не удалось получить погоду. Проверь название города."

    description = data["weather"][0]["description"]
    temp = data["main"]["temp"]
    feels = data["main"]["feels_like"]

    return f"Погода в {city}: {description}, {temp}°C (ощущается как {feels}°C)."


# ---- ПРЕОБРАБОТКА ТЕКСТА ----
def preprocess(text):
    tokens = nltk.word_tokenize(text.lower())
    stems = [stemmer.stem(t) for t in tokens]
    return stems


# ---- ОБРАБОТКА СООБЩЕНИЯ ----
def generate_response(text):
    stems = preprocess(text)

    # 1) Погода
    for kw in weather_keywords:
        if stemmer.stem(kw) in stems:
            return get_weather()

    # 2) Привет и другие ключевые слова
    for kw in responses:
        if stemmer.stem(kw) in stems:
            return responses[kw]

    return "Я пока не знаю, что ответить."


# ---- ОБРАБОТЧИКИ ТЕЛЕГРАМ-БОТА ----
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Я чат-бот на NLTK. Спроси меня о погоде!")

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    reply = generate_response(user_text)
    await update.message.reply_text(reply)


# ---- ЗАПУСК БОТА ----
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
