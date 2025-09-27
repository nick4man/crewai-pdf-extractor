#!/usr/bin/env python3
"""
Скрипт для автоматического создания .env файла
"""

import os
import json
import getpass

def create_env_file():
    """Создает .env файл на основе конфигурации"""
    
    # Проверьте наличие файлов конфигурации
    if not os.path.exists('credentials.json'):
        print("❌ Файл credentials.json не найден!")
        print("Сначала запустите fix_setup.py или настройте Google Cloud вручную")
        return False
    
    if not os.path.exists('google_config.json'):
        print("❌ Файл google_config.json не найден!")
        print("Сначала запустите create_google_structure.py")
        return False
    
    try:
        # Загрузите конфигурацию Google
        with open('google_config.json', 'r') as f:
            google_config = json.load(f)
        
        print("🔑 Настройка переменных окружения")
        print("=" * 40)
        
        # Получите OpenAI API ключ
        print("Для работы CrewAI необходим OpenAI API ключ.")
        print("Получите его на https://platform.openai.com/api-keys")
        print()
        
        openai_key = getpass.getpass("Введите ваш OpenAI API ключ: ")
        
        if not openai_key or not openai_key.startswith('sk-'):
            print("⚠️  Предупреждение: Ключ OpenAI не похож на стандартный формат")
            confirm = input("Продолжить? (y/N): ")
            if confirm.lower() != 'y':
                print("❌ Отменено пользователем")
                return False
        
        # Создайте содержимое .env файла
        env_content = f"""# Google API Credentials
GOOGLE_APPLICATION_CREDENTIALS=./credentials.json
GOOGLE_SHEETS_ID={google_config['spreadsheet_id']}

# OpenAI API (для CrewAI)
OPENAI_API_KEY={openai_key}

# Настройки проекта
PROJECT_ROOT=./pdfextractor
PDF_FOLDERS_BASE_PATH=./PDF_FOLDERS

# Дополнительные настройки
LOG_LEVEL=INFO

# Папки Google Drive (для справки)
"""
        
        # Добавьте информацию о папках
        for name, folder_id in google_config['folders'].items():
            env_content += f"# {name}: {folder_id}\n"
        
        # Сохраните .env файл
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print("\n✅ Файл .env создан успешно!")
        print("=" * 40)
        print("\n📋 Содержимое .env:")
        print("-" * 30)
        print(env_content)
        
        print("\n🎉 Настройка окружения завершена!")
        print("=" * 40)
        print("📋 Следующие шаги:")
        print("1. python test_system.py  # Тестирование системы")
        print("2. python main.py         # Запуск системы")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при создании .env файла: {str(e)}")
        return False

def main():
    """Основная функция"""
    print("🚀 Создание файла конфигурации .env")
    print("=" * 40)
    
    success = create_env_file()
    
    if not success:
        print("\n🔧 Возможные решения:")
        print("1. Убедитесь, что файлы credentials.json и google_config.json существуют")
        print("2. Запустите fix_setup.py для настройки Google Cloud")
        print("3. Запустите create_google_structure.py для создания структуры")

if __name__ == "__main__":
    main()
