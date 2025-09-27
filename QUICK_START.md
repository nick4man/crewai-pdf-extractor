# 🚀 Быстрый старт PDF Data Extractor

## 📋 Созданные файлы

✅ **Все необходимые файлы созданы:**

### Основные модули:
- `main.py` - точка входа в систему
- `config.py` - конфигурация
- `google_integration.py` - работа с Google API
- `crew_agents.py` - CrewAI агенты
- `data_processor.py` - обработка данных
- `data_manager.py` - управление данными
- `utils.py` - утилиты
- `test_system.py` - тестирование

### Скрипты автоматизации:
- `fix_setup.py` - автоматическое исправление проблем Google Cloud
- `create_google_structure.py` - создание структуры Google Sheets и Drive
- `create_env_file.py` - создание .env файла
- `setup_google_infrastructure.sh` - полная настройка Google Cloud

### Документация:
- `README.md` - основная документация
- `SETUP_GUIDE.md` - подробное руководство по настройке
- `ARCHITECTURE.md` - архитектура системы
- `PROJECT_SUMMARY.md` - сводка проекта

## 🎯 Быстрый запуск (3 шага)

### Шаг 1: Установка зависимостей
```bash
pip install -r requirements.txt
```

### Шаг 2: Автоматическая настройка
```bash
# Исправление проблем Google Cloud
python fix_setup.py

# Создание структуры Google Sheets и Drive
python create_google_structure.py

# Создание .env файла
python create_env_file.py
```

### Шаг 3: Тестирование и запуск
```bash
# Тестирование системы
python test_system.py

# Запуск системы
python main.py
```

## 🔧 Альтернативные способы настройки

### Вариант A: Полная автоматизация (Linux/Mac)
```bash
chmod +x setup_google_infrastructure.sh
./setup_google_infrastructure.sh
python create_google_structure.py
python create_env_file.py
```

### Вариант B: Ручная настройка
Следуйте инструкциям в `SETUP_GUIDE.md`

## 🆘 Решение проблем

### Если возникли ошибки:
1. **Запустите диагностику:** `python fix_setup.py`
2. **Проверьте логи:** `python test_system.py`
3. **Обратитесь к документации:** `SETUP_GUIDE.md`

### Частые проблемы:
- ❌ `credentials.json не найден` → запустите `python fix_setup.py`
- ❌ `google_config.json не найден` → запустите `python create_google_structure.py`
- ❌ `OpenAI API ошибка` → проверьте ключ в `.env`

## 📊 Что делает система

1. **Извлекает данные** из PDF файлов (счета-фактуры)
2. **Обрабатывает** с помощью ИИ-агентов CrewAI
3. **Сохраняет результаты** в Google Sheets
4. **Создает отчеты** и аналитику

## 🎉 Готово!

После выполнения всех шагов система готова к работе с PDF файлами!
