# All AI
# Version 1.0.

from telebot import TeleBot, types
from models import MODELS
import json, os, time, atexit
import chat_base

with open("settings.json") as file:
    data = json.load(file)
    bot = TeleBot(data["tg_token"])

Group = types.InlineKeyboardMarkup
Button = types.InlineKeyboardButton
butt_hand = bot.callback_query_handler

chatman = chat_base.ChatManager.load() if os.path.exists("chat_base.json") else chat_base.ChatManager()


def botsend(message, text, group=Group()):
    return bot.send_message(message.chat.id if isinstance(message, types.Message) else message, text, reply_markup=group, parse_mode="HTML")
   
def aisend(message: types.Message, chat_id):
    username = message.from_user.username
    input = message.text
    chat = chatman[username][chat_id]
    start_time = time.time_ns() / 1_000_000_000
    hmm_message = botsend(message, "Думаю...")
    result = chat.send("user", input)
    bot.delete_message(message.chat.id, hmm_message.message_id)
    group = Group()
    group.add(Button("Или закрыть чат ❌", callback_data="return_to_start")) 
    try:
        result = f"""Думал {time.time_ns() / 1_000_000_000 - start_time} секунд(ы)

{"<b>Рассуждения: </b>\n{}\n\n\n\n\n<b>Итоговый ответ: </b> {}".format(result["resg"], result["text"]) if result["resg"] is not None else result["text"]}



<i>С нетерпением жду Вашего следующего запроса!</i>"""
        botsend(message, result, group)
    except:
        for x in range(0, len(result), 4096):
            botsend(message.chat.id, result[x:x+4096], group)
            time.sleep(3)

    
    bot.register_next_step_handler(message, aisend, chat_id)
        
    
@bot.message_handler(commands=["start"])
@bot.callback_query_handler(lambda call: call.data == "return_to_start")
def main(message: types.Message):
    first_name = message.from_user.username
    if isinstance(message, types.CallbackQuery):
        message = message.message
        bot.clear_step_handler_by_chat_id(chat_id=message.chat.id)

    group = Group()
    group.add(Button("💬 Чаты", callback_data="chats"))
    group.add(Button("Помощь", callback_data="help"))
    
    botsend(message, f"<b> Добро пожаловать, {message.from_user.first_name}!</b> \n\nВ этом боте мы обеспечиваем доступ более чем  " + 
                      "к 14 нейросетям абсолютно бесплатно! Также с нашим ботом вы получите возможность говорить с этими нейросетями " + 
                      "сколько вздумается и неограниченное количество чатов поможет вам в этом.", group)

@butt_hand(lambda call: call.data == "chats")
def open_chats(call: types.CallbackQuery):
    username = call.from_user.username
    try:
        chatman.users[username]
    except:
        chatman.new_user(username)
        group = Group()
        group.add(Button("➕ Создать", callback_data="new_chat"))
        botsend(call.message, "У вас ещё нет созданных чатов. Давайте же создадим первый!", group)
        return

    chats = chatman.users[username]
    if not chats: 
        group = Group()
        group.add(Button("➕ Создать", callback_data="new_chat"))
        botsend(call.message, "У вас ещё нет созданных чатов. Давайте же создадим первый!", group)
        return

    group = Group(row_width=2)
    for index, item in enumerate(chats):
        group.add(Button(item[0].content, callback_data=f"open_chat_{index}"))

    group.add(Button("➕ Создать чат", callback_data="new_chat"), row_width=1)

    botsend(call.message, "Ваши чаты:", group)

@butt_hand(lambda call: call.data == "new_chat")
def new_chat(call: types.CallbackQuery):
    group = Group()
    for index, item in enumerate(MODELS[:16]):
        group.add(Button(item["name"], callback_data=f"new_chat_{index}"))
    botsend(call.message, "<b>Содаём новый чат!</b> \n\n\nДля начала необходимо выбрать модель, " + 
                          "с которой вы будете общаться на протяжении всего этого чата. Помните, что рекоммендуется " + 
                          "придерживаться малых размеров чатов: у некоторых моделей установлен лимит для запоминания " + 
                          "диалога; оптимальный максиум длины чата -- около 25 сообщений, каждое из которых на весь " + 
                          "экран современного телефона.", group)
    
@butt_hand(lambda call: "new_chat_" in call.data and "OK" not in call.data)
def new_chat2(call):
    model = MODELS[int(call.data[len("new_chat_"):])]
    group = Group(row_width=2)
    group.add(Button("🆗", callback_data=call.data + "OK"))
    botsend(call.message, f"Вы выбрали модель {model["name"]}. \nЛимит запоминания диалога: около {model["context_len"]} слов(а). Эта модель сильна в: <b>{model["spec"]}</b>. Пожалуйста, потвердите.", group)
    
@butt_hand(lambda call: "new_chat_" in call.data and "OK" in call.data)
def new_chat3(call: types.CallbackQuery):
    model = MODELS[int(call.data[len("new_chat_"):-2])]
    new_chat_index = chatman.add_chat(call.from_user.username, model["name"], model["sysname"])
    botsend(call.message, f"<b>Успех!</b> Чат создан, теперь в нём можно общаться с нейросетью {model["name"]}. Отправьте первое сообщение " +
                           "для начала диалога или /start для возврата.")
        
    bot.register_next_step_handler(call.message, aisend, new_chat_index)

@butt_hand(lambda call: "open_chat_" in call.data)
def open_chat(call: types.CallbackQuery):
    username = call.from_user.username
    chat_id = int(call.data[len("open_chat_"):])
    chat = chatman[username][chat_id]
    botsend(call.message, f"Вы в чате с первым запросом \"{chat.get_history()[0]}\". \n<b>Готов к запросам!</b>")

    bot.register_next_step_handler(call.message, aisend, chat_id)


@bot.message_handler(content_types=["voice"])
def answer_voise(message):
    botsend(message, "У пока не умею разпозновать голосовые сообщения. Напишите текстом.")



@butt_hand(lambda call: call.data == "help")
def bothelp(call):
    botsend(call.message, "Поддержка -- @I_TheAdmin")


@atexit.register
def save_base():
    chatman.save()


print("Go!")

bot.polling()