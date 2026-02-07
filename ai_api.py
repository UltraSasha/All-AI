import requests, json

with open("settings.json") as file:
    data = json.load(file)
    API_KEY = data["or_token"]

API_URL = "https://openrouter.ai/api/v1/chat/completions"

def send(model, messages):
    # Заголовок запроса
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    # Тело запроса (промт и параметры)
    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": 10_000,
        "temperature": 0.6
    }

    # Отправка запроса
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        
        # Проверка статуса ответа
        if response.status_code == 200:
            result = response.json()
            output = result["choices"]
            if len(output) == 2:
                reasoning = output[0]["message"]["content"]
                text = output[1]["message"]["content"]
                return {"resg": reasoning, "text": text}
            else:
                return {"resg": None, "text": output[0]["message"]["content"]}
        else:
            return {"resg": None, "text": f"Извините, произошла ошибка {response.status_code} на стороне сервера: {response.text}"}


    except requests.exceptions.RequestException as e:
        return {"resg": None, "text": f"Извините, произошла ошибка на стороне сервера: {e}"}