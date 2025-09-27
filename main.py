#!/usr/bin/env python3
"""
Основной модуль для извлечения данных из PDF-файлов
Использует CrewAI для автоматизации процесса
"""

import os
import sys
from pathlib import Path

# Добавляем путь к проекту
sys.path.append(str(Path(__file__).parent))

from config import Config
from google_integration import GoogleSheetsManager, GoogleDriveManager
from crew_agents import PDFDataExtractionCrew

def main():
    """Основная функция для запуска процесса извлечения данных"""
    
    print("🚀 Запуск системы извлечения данных из PDF")
    print("=" * 50)
    
    # Инициализация конфигурации
    config = Config()
    
    # Проверяем наличие необходимых переменных окружения
    required_vars = [
        'GOOGLE_APPLICATION_CREDENTIALS',
        'GOOGLE_SHEETS_ID', 
        'OPENAI_API_KEY'
    ]
    
    missing_vars = [var for var in required_vars if not getattr(config, var)]
    if missing_vars:
        print(f"❌ Отсутствуют обязательные переменные окружения: {', '.join(missing_vars)}")
        print("Создайте файл .env на основе .env.example")
        return
    
    try:
        # Инициализируем Google интеграцию
        print("📊 Подключение к Google Sheets...")
        sheets_manager = GoogleSheetsManager(config)
        
        print("📁 Подключение к Google Drive...")
        drive_manager = GoogleDriveManager(config)
        
        # Получаем список листов из Google Sheets
        print("📋 Получение списка файлов для обработки...")
        sheet_names = sheets_manager.get_sheet_names()
        print(f"Найдено листов: {len(sheet_names)}")
        
        # Инициализируем CrewAI команду
        print("🤖 Инициализация CrewAI агентов...")
        crew = PDFDataExtractionCrew(config, sheets_manager, drive_manager)
        
        # Обрабатываем каждый лист
        for sheet_name in sheet_names:
            print(f"\n📄 Обработка листа: {sheet_name}")
            print("-" * 30)
            
            # Создаем задачу для CrewAI
            result = crew.extract_data_from_sheet(sheet_name)
            
            if result:
                print(f"✅ Данные из листа '{sheet_name}' успешно извлечены")
            else:
                print(f"❌ Ошибка при извлечении данных из листа '{sheet_name}'")
        
        print("\n🎉 Процесс извлечения данных завершен!")
        
    except Exception as e:
        print(f"❌ Критическая ошибка: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
