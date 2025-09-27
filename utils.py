"""
Утилиты для работы с проектом
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import json
import logging

def setup_logging(log_level: str = "INFO") -> None:
    """Настраивает логирование"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('pdf_extractor.log', encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def create_project_structure(base_path: str = "./pdfextractor") -> None:
    """Создает структуру папок проекта"""
    paths = [
        f"{base_path}/PDF_FOLDERS",
        f"{base_path}/logs",
        f"{base_path}/temp",
        f"{base_path}/exports"
    ]
    
    for path in paths:
        Path(path).mkdir(parents=True, exist_ok=True)
        print(f"📁 Создана папка: {path}")

def validate_environment() -> Dict[str, bool]:
    """Проверяет настройки окружения"""
    from config import Config
    
    config = Config()
    validation = {}
    
    # Проверяем переменные окружения
    required_vars = [
        'GOOGLE_APPLICATION_CREDENTIALS',
        'GOOGLE_SHEETS_ID',
        'OPENAI_API_KEY'
    ]
    
    for var in required_vars:
        validation[f"env_{var}"] = bool(getattr(config, var))
    
    # Проверяем файл учетных данных Google
    if config.GOOGLE_APPLICATION_CREDENTIALS:
        validation["google_credentials_file"] = os.path.exists(config.GOOGLE_APPLICATION_CREDENTIALS)
    
    # Проверяем доступность папок
    validation["project_folder"] = os.path.exists(config.PROJECT_ROOT)
    validation["pdf_folders"] = os.path.exists(config.PDF_FOLDERS_BASE_PATH)
    
    return validation

def print_validation_report(validation: Dict[str, bool]) -> None:
    """Выводит отчет о валидации"""
    print("\n🔍 Отчет о настройке окружения:")
    print("=" * 40)
    
    for key, status in validation.items():
        status_icon = "✅" if status else "❌"
        print(f"{status_icon} {key}: {'OK' if status else 'ОШИБКА'}")
    
    all_ok = all(validation.values())
    print(f"\n{'🎉 Все проверки пройдены!' if all_ok else '⚠️ Требуется настройка окружения'}")

def save_config_template() -> None:
    """Создает шаблон файла конфигурации"""
    template_content = """# Конфигурация для извлечения данных из PDF
# Скопируйте этот файл в .env и заполните вашими данными

# Google API Credentials
GOOGLE_APPLICATION_CREDENTIALS=path/to/your/credentials.json
GOOGLE_DRIVE_FOLDER_ID=your_drive_folder_id
GOOGLE_SHEETS_ID=your_sheets_id

# OpenAI API (для CrewAI)
OPENAI_API_KEY=your_openai_api_key

# Настройки проекта
PROJECT_ROOT=./pdfextractor
PDF_FOLDERS_BASE_PATH=./PDF_FOLDERS

# Дополнительные настройки
LOG_LEVEL=INFO
"""
    
    with open('.env.template', 'w', encoding='utf-8') as f:
        f.write(template_content)
    
    print("📄 Создан шаблон конфигурации: .env.template")

def create_readme() -> None:
    """Создает файл README с инструкциями"""
    readme_content = """# PDF Data Extractor

Система автоматического извлечения данных из PDF-файлов с использованием CrewAI.

## Возможности

- 📄 Извлечение данных из счетов-фактур
- 🤖 Автоматизация с помощью CrewAI агентов
- 📊 Интеграция с Google Sheets
- 📁 Работа с Google Drive
- 📈 Создание сводных отчетов
- 💾 Экспорт в Excel

## Установка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Настройте переменные окружения:
```bash
cp .env.template .env
# Отредактируйте .env файл
```

3. Получите учетные данные Google:
   - Создайте проект в Google Cloud Console
   - Включите APIs: Google Sheets API, Google Drive API
   - Создайте сервисный аккаунт
   - Скачайте JSON файл с ключами

4. Настройте OpenAI API ключ для CrewAI

## Использование

```bash
python main.py
```

## Структура проекта

```
pdfextractor/
├── main.py                 # Основной модуль
├── config.py              # Конфигурация
├── google_integration.py  # Работа с Google сервисами
├── crew_agents.py         # CrewAI агенты
├── data_processor.py      # Обработка данных
├── data_manager.py        # Управление данными
├── utils.py              # Утилиты
├── requirements.txt      # Зависимости
└── PDF_FOLDERS/         # Папки с PDF файлами
```

## Поддерживаемые форматы данных

- Номер документа
- Дата документа
- Наименование материала
- Количество
- Единица измерения
- Общая стоимость (с НДС)
- Цена за единицу

## Особенности

- Автоматическое определение стоимости с НДС (наибольшее число)
- Специальная обработка "Доставки" (количество: 1, единица: шт)
- Расчет цены за единицу
- Валидация извлеченных данных
"""
    
    with open('README.md', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("📖 Создан файл README.md")

def test_pdf_extraction(pdf_path: str) -> None:
    """Тестирует извлечение данных из одного PDF файла"""
    try:
        from crew_agents import PDFDataExtractionCrew
        from config import Config
        from google_integration import GoogleSheetsManager, GoogleDriveManager
        
        print(f"🧪 Тестирование извлечения из файла: {pdf_path}")
        
        if not os.path.exists(pdf_path):
            print(f"❌ Файл не найден: {pdf_path}")
            return
        
        config = Config()
        
        # Инициализируем менеджеры (для теста можно использовать заглушки)
        sheets_manager = None  # GoogleSheetsManager(config)
        drive_manager = None   # GoogleDriveManager(config)
        
        # Создаем CrewAI команду
        crew = PDFDataExtractionCrew(config, sheets_manager, drive_manager)
        
        # Тестируем извлечение
        result = crew._extract_data_from_pdf(pdf_path)
        
        if result:
            print(f"✅ Извлечено {len(result)} записей")
            for i, item in enumerate(result[:3]):  # Показываем первые 3
                print(f"  {i+1}. {item}")
        else:
            print("❌ Данные не извлечены")
            
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {str(e)}")

def cleanup_temp_files() -> None:
    """Очищает временные файлы"""
    temp_dirs = ['temp', 'PDF_FOLDERS']
    
    for temp_dir in temp_dirs:
        if os.path.exists(temp_dir):
            import shutil
            shutil.rmtree(temp_dir)
            print(f"🗑️ Очищена папка: {temp_dir}")

if __name__ == "__main__":
    # Создаем структуру проекта
    create_project_structure()
    
    # Создаем шаблоны
    save_config_template()
    create_readme()
    
    # Проверяем окружение
    validation = validate_environment()
    print_validation_report(validation)
