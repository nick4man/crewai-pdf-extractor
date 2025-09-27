import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class Config:
    """Конфигурация проекта для извлечения данных из PDF"""
    
    # Google API настройки
    GOOGLE_APPLICATION_CREDENTIALS = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    GOOGLE_DRIVE_FOLDER_ID = os.getenv('GOOGLE_DRIVE_FOLDER_ID')
    GOOGLE_SHEETS_ID = os.getenv('GOOGLE_SHEETS_ID')
    
    # OpenAI API для CrewAI
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # Настройки проекта
    PROJECT_ROOT = os.getenv('PROJECT_ROOT', './pdfextractor')
    PDF_FOLDERS_BASE_PATH = os.getenv('PDF_FOLDERS_BASE_PATH', './PDF_FOLDERS')
    
    # Столбцы для извлечения данных из счетов-фактур
    INVOICE_COLUMNS = [
        'Номер документа',
        'Дата документа', 
        'Материал',
        'Кол-во',
        'Ед-изм',
        'Общая стоимость',
        'Цена за ед.'
    ]
    
    # Специальные правила для доставки
    DELIVERY_ITEM_NAME = "Доставка"
    DELIVERY_QUANTITY = 1
    DELIVERY_UNIT = "шт"
