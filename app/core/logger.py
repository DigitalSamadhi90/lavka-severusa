import os
import logging
from logging.handlers import TimedRotatingFileHandler

# Создаем директорию для логов в корне проекта, если её нет
LOG_DIR = os.path.join(os.getcwd(), "logs")
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

LOG_FILE_PATH = os.path.join(LOG_DIR, "app.log")

# Определяем формат логирования
LOG_FORMAT = "%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

def setup_logging():
    """
    Настройка глобального логирования приложения.
    Выводит логи в консоль и записывает в ротируемые по дням файлы.
    """
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Очищаем старые обработчики, если они были (защита от дублирования логов)
    if logger.hasHandlers():
        logger.handlers.clear()

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    # 1. Обработчик для вывода в консоль
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)
    logger.addHandler(console_handler)

    # 2. Обработчик для записи в файл с ротацией в полночь (midnight)
    # backupCount=30 означает, что хранятся логи за последние 30 дней
    file_handler = TimedRotatingFileHandler(
        filename=LOG_FILE_PATH,
        when="midnight",
        interval=1,
        backupCount=30,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)
    logger.addHandler(file_handler)

    logging.info("Система логирования успешно инициализирована. Ротация: 30 дней.")

# Инициализируем при импорте модуля
setup_logging()