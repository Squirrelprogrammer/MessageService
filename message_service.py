import os
import smtplib
import requests


# Конфигурация (данные почты, twilio и telegram, с которых отправляют)
# нужно прописать свои данные в переменной окружения, если нет, то возьмутся из кода
EMAIL_USERNAME = os.environ.get('EMAIL_USERNAME', '...')  # почта
EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD', '...')  # пароль
EMAIL_SMTP_PORT = int(os.environ.get('EMAIL_SMTP_PORT', 587))
EMAIL_SMTP_SERVER = os.environ.get('EMAIL_SMTP_SERVER', '...')  # домен почты

TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', '...')
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '...')
TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', '...')

# можно получить, создав бота через @BotFather
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '...')


# Отправка письма на Email
def _send_email(email, message):
    try:
        with smtplib.SMTP(EMAIL_SMTP_SERVER, EMAIL_SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_USERNAME, EMAIL_PASSWORD)
            msg = f"Subject: Уведомление\n\n{message}"
            server.sendmail(EMAIL_USERNAME, email, msg)
        print(f"Сообщение отправлено на {email}")
        return True
    except Exception as e:
        print(f"Ошибка при отправке email: {e}")
        return False


# Отправка SMS через Twilio, не проверяла, там платная регистрация
def _send_sms(phone, message):
    url = f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_ACCOUNT_SID}/Messages.json"
    data = {
        'From': TWILIO_PHONE_NUMBER,
        'To': phone,
        'Body': message
    }
    auth = (TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    try:
        response = requests.post(url, data=data, auth=auth)
        if response.status_code == 201:
            print(f"SMS отправлено на {phone}")
            return True
        else:
            print(f"Ошибка при отправке SMS: {response.status_code} - {response.reason}")
            return False
    except Exception as e:
        print(f"Исключение при отправке SMS: {e}")
        return False


# Отправка сообщения в Telegram
def _send_telegram(telegram_id, message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {
        'chat_id': telegram_id,
        'text': message
    }
    try:
        response = requests.post(url, data=data)
        result = response.json()
        if result.get('ok'):
            print(f"Сообщение отправлено через Telegram на {telegram_id}")
            return True
        else:
            print(f"Ошибка в Telegram API: {result}")
            return False
    except Exception as e:
        print(f"Исключение при отправке через Telegram: {e}")
        return False


def send_notification(user, message):
    channels = [
        ('Email', _send_email, user.get('email')),
        ('SMS', _send_sms, user.get('phone')),
        ('Telegram', _send_telegram, user.get('telegram_id')),
    ]

    for name, sender_func, contact in channels:
        if contact:
            print(f"Пробуем отправить через {name}...")
            success = sender_func(contact, message)
            if success:
                return True
            else:
                print(f"Через {name} не получилось отправить уведомление, пробуем другой способ.")
    print("Все способы не сработали.")
    return False


# Данные того, кому отправляют
user = {
    'email': 'user@example.com',
    'phone': '+79991234567',
    # можно узнать по ссылке: https://api.telegram.org/bot<token>/getUpdates
    'telegram_id': '214941726' # если переписываться с созданным ботом
}

message = "Test"
send_notification(user, message)
