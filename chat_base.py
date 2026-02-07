import ai_api

import json

class Message:
    def __init__(self, type, role, content):
        self.type, self.role, self.content = type, role, content
    
    def __str__(self):
        return str(self.__dict__)
        
    def toDict(self):
        return self.__dict__
    
    @classmethod
    def load(cls, obj_dict):
        obj = cls(obj_dict["type"], obj_dict["role"], obj_dict["content"])
        return obj

class Chat:
    def __init__(self, str_model, model_id):
        self.str_model, self.model_id = str_model, model_id
        self.messages = []
    
    def send(self, role, content):
        curr_message = Message("message", role, content)
        self.messages.append(curr_message)
        ai_answer: str = ai_api.send(self.model_id, list([i.toDict() for i in self.messages]))

        if ai_answer["resg"] is not None:
            self.messages.append(Message("reasoning", "assistant", ai_answer["text"]))

        self.messages.append(Message("output_text", "assistant", ai_answer["text"]))

        return ai_answer
    
    def get_history(self):
        return self.messages
    
    def __str__(self):
        return str(self.__dict__)
    
    @classmethod
    def load(cls, obj_dict):
        obj = cls(obj_dict["str_model"], obj_dict["model_id"])
        obj_dict["messages"].reverse()
        for index, item in enumerate(obj_dict["messages"]):
            obj_dict["messages"][index] = Message.load(item)

        obj.messages = obj_dict["messages"]

        return obj

    
class ChatManager:
    def __init__(self):
        self.users = {}
    
    def __getitem__(self, item_name):
        return self.users[item_name]
    
    def new_user(self, username: str):
        self.users[username] = []
    
    def add_chat(self, username, str_model, model_id):
        new_chat = Chat(str_model, model_id)
        self.users[username].append(new_chat)
        return self.users[username].index(new_chat)

    def save(self):
        for username, item in self.users.items():
            self.users[username] = str(item)

        with open("chat_base.json", "w") as file:
            json.dump(self.users, file)

    @classmethod
    def load(cls):
        with open("chat_base.json") as file:
            data = json.load(file)

        for index in data:
            rev_data = eval(data[index]).copy()
            rev_data.reverse()
            for jndex, jtem in enumerate(rev_data):
                rev_data[jndex] = Chat.load(jtem)

        obj = cls.__new__(cls)
        obj.users = data

        return obj