
import telegram
import config.config as config
import sys
import os
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))


class Telegram:
    def __init__(self):
        logging.info("Telegram initialized")

    def send_message(self, message):
        try:
            # Para obtener el id del chat en telegram
            # https://api.telegram.org/bot(TOKEN)/getupdates#

            message = message.replace('\'', '')
            message = message.replace('"', '')
            message = message.replace('\\', '')
            message = message.replace('/', '')

            bot = telegram.Bot(token=config.TELEGRAM_TOKEN)
            bot.send_message(
                text=str(message),
                chat_id=config.TELEGRAM_CHAT_ID
            )

        except Exception as e:
            logging.error(f"Bioplanta Error telegram: {e}")