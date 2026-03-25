import requests
import urllib3

# Отключаем предупреждения SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# === НАСТРОЙКИ GigaChat ===
AUTH_KEY = "MDE5ZDI2MWItYjkxNS03NjNkLTllZTktNmE0YzI3MWEzMDY5OmMxZGJlZTNiLTdiOTYtNGVkOC05YmM1LTEzYTUyMzI3ZDE4Yw=="

def get_access_token(auth_key):
    """Получение Access Token"""
    url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    
    headers = {
        "Authorization": f"Basic {auth_key}",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
        "RqUID": "550e8400-e29b-41d4-a716-446655440000"  # UUID формат
    }
    
    # Важно: scope в теле, не в заголовках
    payload = "scope=GIGACHAT_API_PERS"
    
    response = requests.post(
        url, 
        headers=headers, 
        data=payload,
        verify=False,
        timeout=30
    )
    
    print(f"Статус: {response.status_code}")
    print(f"Ответ: {response.text[:200]}...")
    
    response.raise_for_status()
    return response.json()["access_token"]

def generate_code(user_prompt: str, access_token: str) -> str:
    """Генерация кода"""
    url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    data = {
        "model": "GigaChat",
        "messages": [
            {
                "role": "system",
                "content": "Ты — помощник по программированию. Пиши только рабочий код на Python."
            },
            {
                "role": "user",
                "content": f"Напиши код: {user_prompt}"
            }
        ],
        "temperature": 0.3
    }
    
    response = requests.post(url, headers=headers, json=data, verify=False)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

def main():
    user_input = input("Что нужно сделать? > ")
    
    print("\nПолучение токена...")
    try:
        token = get_access_token(AUTH_KEY)
        print(f"Токен: {token[:20]}...")
    except Exception as e:
        print(f"Ошибка: {e}")
        return
    
    print("Генерация кода...")
    try:
        generated_code = generate_code(user_input, token)
    except Exception as e:
        print(f"Ошибка: {e}")
        return
    
    clean_code = generated_code.replace("```python", "").replace("```", "").strip()
    
    print("\n" + "="*60)
    print("СГЕНЕРИРОВАННЫЙ КОД:")
    print("="*60)
    print(clean_code)
    print("="*60)
    
    confirm = input("\nВыполнить? (yes/no): ").lower().strip()
    if confirm == "yes":
        try:
            exec(clean_code)
        except Exception as e:
            print(f"Ошибка: {e}")
    else:
        print("Отменено.")

if __name__ == "__main__":
    main()