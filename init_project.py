#!/usr/bin/env python3
"""
Скрипт инициализации проекта PDF Data Extractor
"""

import os
import sys
from pathlib import Path

def main():
    """Основная функция инициализации"""
    print("🚀 Инициализация проекта PDF Data Extractor")
    print("=" * 50)
    
    # Создаем структуру папок
    create_project_structure()
    
    # Создаем шаблоны файлов
    create_template_files()
    
    # Выводим инструкции
    print_instructions()
    
    print("\n✅ Проект инициализирован!")
    print("📖 Следуйте инструкциям в SETUP_GUIDE.md для настройки")

def create_project_structure():
    """Создает структуру папок проекта"""
    print("\n📁 Создание структуры папок...")
    
    folders = [
        "PDF_FOLDERS",
        "logs", 
        "temp",
        "exports"
    ]
    
    for folder in folders:
        Path(folder).mkdir(parents=True, exist_ok=True)
        print(f"  ✅ Создана папка: {folder}")

def create_template_files():
    """Создает шаблоны файлов"""
    print("\n📄 Создание шаблонов файлов...")
    
    # Создаем .env.template
    env_template = """# Конфигурация для извлечения данных из PDF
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
        f.write(env_template)
    print("  ✅ Создан .env.template")
    
    # Создаем .gitignore
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
env/
ENV/

# Environment variables
.env
.env.local
.env.production

# Google credentials
credentials.json
token.json

# Logs
*.log
logs/

# Temporary files
temp/
*.tmp

# PDF files
PDF_FOLDERS/
*.pdf

# Exports
exports/
*.xlsx
*.csv

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
"""
    
    with open('.gitignore', 'w', encoding='utf-8') as f:
        f.write(gitignore_content)
    print("  ✅ Создан .gitignore")

def print_instructions():
    """Выводит инструкции по настройке"""
    print("\n📋 Следующие шаги:")
    print("=" * 30)
    
    instructions = [
        "1. Установите зависимости: pip install -r requirements.txt",
        "2. Настройте Google API (следуйте SETUP_GUIDE.md)",
        "3. Получите OpenAI API ключ",
        "4. Создайте файл .env на основе .env.template",
        "5. Запустите тесты: python test_system.py",
        "6. Запустите систему: python main.py"
    ]
    
    for instruction in instructions:
        print(f"  {instruction}")
    
    print(f"\n📚 Документация:")
    print(f"  📖 README.md - общее описание проекта")
    print(f"  🚀 SETUP_GUIDE.md - подробная инструкция по настройке")
    print(f"  🧪 test_system.py - тестирование системы")

if __name__ == "__main__":
    main()
