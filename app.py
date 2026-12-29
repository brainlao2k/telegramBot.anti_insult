import telebot
import os
from dotenv import load_dotenv
from better_profanity import profanity
from flask import Flask , request , abort

app = Flask(__name__)

load_dotenv()
bot_api = os.getenv("API_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

bot = telebot.TeleBot(bot_api)

bot.set_my_commands([
    telebot.types.BotCommand("start" , "Start the bot")
])
content=[]
with open("list.txt","r") as f:
    content = set(f.read().lower().split())

@bot.message_handler(commands=["start"])
def strat_bot(message):
    welcome_text = f"welcome user {message.from_user.first_name} , ceci est votre bot anti-insulte et anti spam , il va bannir un utilisateur qui spam des messages et restreindre sur ceux qui insulte "

    bot.send_message(message.chat.id , welcome_text)

@bot.message_handler(func = lambda message : True)
def text_verify(message):

    if not message.text:
        return 

    texte = message.text.lower().split()

    for word in texte:
       if profanity.contains_profanity(word) or word in content:
          try:
            bot.delete_message(message.chat.id , message.message_id)
          except telebot.apihelper.ApiTelegramException as e:
            print(e)
          break


@app.route("/api/webhook", methods=["POST"])
def webhook():

    secret = request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token"
    )

    if secret != WEBHOOK_SECRET:
        abort(403)

    update = request.get_json()

    bot.process_new_updates([
        telebot.types.Update.de_json(update)
    ])

    return "OK", 200


