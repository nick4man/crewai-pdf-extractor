# 🚀 Руководство по настройке PDF Data Extractor

## 📋 Пошаговая инструкция

### Шаг 1: Подготовка окружения

1. **Убедитесь, что у вас установлен Python 3.8+**
```bash
python --version
```

2. **Создайте виртуальное окружение (рекомендуется)**
```bash
python -m venv pdf_extractor_env
source pdf_extractor_env/bin/activate  # Linux/Mac
# или
pdf_extractor_env\Scripts\activate     # Windows
```

### Шаг 2: Установка зависимостей

```bash
pip install -r requirements.txt
```

### Шаг 3: Настройка Google API

#### 3.1 Создание проекта в Google Cloud Console

**Вариант A: Через веб-интерфейс**
1. Откройте [Google Cloud Console](https://console.cloud.google.com/)
2. Создайте новый проект:
   - Нажмите "Создать проект"
   - Название: `PDF Data Extractor`
   - Нажмите "Создать"

**Вариант B: Через gcloud CLI**
```bash
# Установите Google Cloud CLI если не установлен
# https://cloud.google.com/sdk/docs/install

# Авторизуйтесь в Google Cloud
gcloud auth login

# Создайте новый проект
gcloud projects create pdf-data-extractor --name="PDF Data Extractor"

# Установите проект по умолчанию
gcloud config set project pdf-data-extractor

# Включите биллинг (замените BILLING_ACCOUNT_ID на ваш)
gcloud billing accounts list
gcloud billing projects link pdf-data-extractor --billing-account=BILLING_ACCOUNT_ID
```

#### 3.2 Включение необходимых API

**Вариант A: Через веб-интерфейс**
1. В боковом меню выберите "APIs & Services" → "Library"
2. Найдите и включите:
   - **Google Sheets API**
   - **Google Drive API**

**Вариант B: Через gcloud CLI**
```bash
# Включите необходимые API
gcloud services enable sheets.googleapis.com
gcloud services enable drive.googleapis.com

# Проверьте статус включенных API
gcloud services list --enabled
```

#### 3.3 Создание сервисного аккаунта

**Вариант A: Через веб-интерфейс**
1. Перейдите в "IAM & Admin" → "Service Accounts"
2. Нажмите "Create Service Account"
3. Заполните данные:
   ```
   Service account name: pdf-extractor
   Service account ID: pdf-extractor
   Description: Сервис для извлечения данных из PDF
   ```
4. Нажмите "Create and Continue"
5. Назначьте роль: `Editor`
6. Нажмите "Done"

**Вариант B: Через gcloud CLI**
```bash
# Создайте сервисный аккаунт
gcloud iam service-accounts create pdf-extractor \
    --display-name="PDF Data Extractor Service Account" \
    --description="Сервис для извлечения данных из PDF"

# Получите email сервисного аккаунта
gcloud iam service-accounts list --filter="displayName:PDF Data Extractor"

# Назначьте роль Editor проекту
gcloud projects add-iam-policy-binding ai-pdf-data-extractor \
    --member="serviceAccount:pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com" \
    --role="roles/editor"
```

#### 3.4 Создание ключей

**Вариант A: Через веб-интерфейс**
1. Найдите созданный сервисный аккаунт в списке
2. Нажмите на email аккаунта
3. Перейдите на вкладку "Keys"
4. Нажмите "Add Key" → "Create new key"
5. Выберите тип: `JSON`
6. Нажмите "Create"
7. Скачайте файл и сохраните как `credentials.json` в папке проекта

**Вариант B: Через gcloud CLI**
```bash
# Создайте и скачайте ключ сервисного аккаунта
gcloud iam service-accounts keys create credentials.json \
    --iam-account=pdf-extractor@pdf-data-extractor.iam.gserviceaccount.com

# Проверьте создание файла
ls -la credentials.json
```

#### 3.5 Дополнительные команды gcloud

```bash
# Просмотр информации о проекте
gcloud config list

# Просмотр всех сервисных аккаунтов
gcloud iam service-accounts list

# Просмотр ролей сервисного аккаунта
gcloud projects get-iam-policy ai-pdf-data-extractor \
    --flatten="bindings[].members" \
    --format="table(bindings.role)" \
    --filter="bindings.members:pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com"

# Просмотр включенных API
gcloud services list --enabled --filter="name:sheets OR name:drive"

# Создание дополнительных ролей (если нужно)
gcloud projects add-iam-policy-binding ai-pdf-data-extractor \
    --member="serviceAccount:pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com" \
    --role="roles/sheets.admin"

gcloud projects add-iam-policy-binding ai-pdf-data-extractor \
    --member="serviceAccount:pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com" \
    --role="roles/drive.admin"
```

### Проблема: Роли sheets.admin и drive.admin не поддерживаются
```
❌ ERROR: Role roles/sheets.admin is not supported for this resource
```

**Причина:** Роли `roles/sheets.admin` и `roles/drive.admin` не поддерживаются на уровне проекта. Доступ к Google Sheets и Drive управляется через общую роль `roles/editor` или через права доступа к конкретным ресурсам.

**Решение:** Используйте только роль `roles/editor` - она предоставляет достаточные права для работы с Google Sheets и Drive API.

```bash
# ✅ Правильно - только роль Editor
gcloud projects add-iam-policy-binding ai-pdf-data-extractor \
    --member="serviceAccount:pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com" \
    --role="roles/editor"
```

### Проблема: Сервисный аккаунт не найден
```
❌ ERROR: Unknown service account
```

**Причина:** Команда выполняется в неправильном проекте или сервисный аккаунт не существует.

**Решение:**
```bash
# 1. Проверьте текущий проект
gcloud config get-value project

# 2. Установите правильный проект
gcloud config set project ai-pdf-data-extractor

# 3. Проверьте существование сервисного аккаунта
gcloud iam service-accounts list

# 4. Если сервисный аккаунт не существует, создайте его
gcloud iam service-accounts create pdf-extractor \
    --display-name="PDF Data Extractor Service Account" \
    --description="Сервис для извлечения данных из PDF"
```

### Шаг 4: Настройка Google Sheets

**Вариант A: Через веб-интерфейс**
1. **Создайте новый Google Sheets документ**
2. **Настройте структуру листов:**
   - Создайте листы с названиями: `РП-1`, `РП-2`, `РП-3` и т.д.
   - Каждый лист соответствует папке в Google Drive

3. **Предоставьте доступ:**
   - Нажмите "Поделиться"
   - Добавьте email сервисного аккаунта (из файла credentials.json)
   - Права: `Редактор`
   - Нажмите "Отправить"

4. **Скопируйте ID документа:**
   - Из URL: `https://docs.google.com/spreadsheets/d/[ID]/edit`
   - Сохраните ID для файла `.env`

**Вариант B: Через gcloud CLI (частичная автоматизация)**
```bash
# Получите email сервисного аккаунта
SERVICE_ACCOUNT_EMAIL=$(gcloud iam service-accounts list --filter="displayName:PDF Data Extractor" --format="value(email)")
echo "Service Account Email: $SERVICE_ACCOUNT_EMAIL"

# Создайте Google Sheets документ (требует ручного создания)
echo "Создайте Google Sheets документ вручную и получите его ID из URL"
echo "URL формат: https://docs.google.com/spreadsheets/d/[SPREADSHEET_ID]/edit"

# После создания документа, предоставьте доступ через API
# (замените SPREADSHEET_ID на реальный ID документа)
# gcloud services enable sheets.googleapis.com
# gsutil iam ch serviceAccount:$SERVICE_ACCOUNT_EMAIL:objectAdmin gs://your-bucket

# Альтернативно, используйте Google Sheets API для создания документа
# (требует дополнительной настройки API)
```

**Автоматизация создания листов через Google Sheets API:**
```bash
# Создайте скрипт для автоматического создания листов
cat > create_sheets_structure.py << 'EOF'
#!/usr/bin/env python3
import os
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Загрузите учетные данные
credentials = service_account.Credentials.from_service_account_file(
    'credentials.json',
    scopes=['https://www.googleapis.com/auth/spreadsheets']
)

# Создайте сервис
service = build('sheets', 'v4', credentials=credentials)

# ID вашего Google Sheets документа
SPREADSHEET_ID = 'YOUR_SPREADSHEET_ID_HERE'

# Список листов для создания
sheet_names = ['РП-1', 'РП-2', 'РП-3', 'РП-4', 'РП-5', 'РП-6', 'РП-7']

# Создайте листы
requests = []
for sheet_name in sheet_names:
    requests.append({
        'addSheet': {
            'properties': {
                'title': sheet_name
            }
        }
    })

if requests:
    body = {'requests': requests}
    result = service.spreadsheets().batchUpdate(
        spreadsheetId=SPREADSHEET_ID,
        body=body
    ).execute()
    print(f"Создано листов: {len(result.get('replies', []))}")
EOF

# Запустите скрипт (после настройки SPREADSHEET_ID)
# python create_sheets_structure.py
```

### Шаг 5: Настройка Google Drive

**Вариант A: Через веб-интерфейс**
1. **Создайте папки в Google Drive:**
   - Создайте папки: `РП-1`, `РП-2`, `РП-3` и т.д.
   - Загрузите PDF файлы в соответствующие папки

2. **Предоставьте доступ:**
   - Для каждой папки:
     - Правый клик → "Поделиться"
     - Добавьте email сервисного аккаунта
     - Права: `Редактор`

**Вариант B: Через gcloud CLI и Google Drive API**
```bash
# Включите Google Drive API (если не включен)
gcloud services enable drive.googleapis.com

# Получите email сервисного аккаунта
SERVICE_ACCOUNT_EMAIL=$(gcloud iam service-accounts list --filter="displayName:PDF Data Extractor" --format="value(email)")

# Создайте скрипт для автоматического создания папок
cat > create_drive_folders.py << 'EOF'
#!/usr/bin/env python3
import os
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Загрузите учетные данные
credentials = service_account.Credentials.from_service_account_file(
    'credentials.json',
    scopes=['https://www.googleapis.com/auth/drive']
)

# Создайте сервис
service = build('drive', 'v3', credentials=credentials)

# Список папок для создания
folder_names = ['РП-1', 'РП-2', 'РП-3', 'РП-4', 'РП-5', 'РП-6', 'РП-7']

# Получите email сервисного аккаунта
service_account_email = credentials.service_account_email

created_folders = {}
for folder_name in folder_names:
    # Создайте папку
    folder_metadata = {
        'name': folder_name,
        'mimeType': 'application/vnd.google-apps.folder'
    }
    
    folder = service.files().create(
        body=folder_metadata,
        fields='id'
    ).execute()
    
    folder_id = folder.get('id')
    created_folders[folder_name] = folder_id
    
    # Предоставьте доступ сервисному аккаунту
    permission = {
        'type': 'user',
        'role': 'writer',
        'emailAddress': service_account_email
    }
    
    service.permissions().create(
        fileId=folder_id,
        body=permission
    ).execute()
    
    print(f"Создана папка '{folder_name}' с ID: {folder_id}")

print("\nСозданные папки:")
for name, folder_id in created_folders.items():
    print(f"  {name}: {folder_id}")
EOF

# Запустите скрипт
# python create_drive_folders.py

# Проверьте созданные папки
cat > list_drive_folders.py << 'EOF'
#!/usr/bin/env python3
from google.oauth2 import service_account
from googleapiclient.discovery import build

credentials = service_account.Credentials.from_service_account_file(
    'credentials.json',
    scopes=['https://www.googleapis.com/auth/drive']
)

service = build('drive', 'v3', credentials=credentials)

# Получите список папок
results = service.files().list(
    q="mimeType='application/vnd.google-apps.folder' and name contains 'РП-'",
    fields="files(id, name)"
).execute()

folders = results.get('files', [])
print("Найденные папки:")
for folder in folders:
    print(f"  {folder['name']}: {folder['id']}")
EOF

# python list_drive_folders.py
```

**Полезные команды gcloud для работы с Google Drive:**
```bash
# Просмотр файлов в Google Drive
gcloud auth application-default login
gcloud config set project pdf-data-extractor

# Установка переменной окружения для Google Drive API
export GOOGLE_APPLICATION_CREDENTIALS="./credentials.json"

# Проверка доступности Google Drive API
gcloud services list --enabled --filter="name:drive"

# Получение информации о сервисном аккаунте
gcloud iam service-accounts describe pdf-extractor@pdf-data-extractor.iam.gserviceaccount.com
```

### Шаг 6: Получение OpenAI API ключа

1. Зарегистрируйтесь на [OpenAI Platform](https://platform.openai.com/)
2. Перейдите в раздел "API Keys"
3. Нажмите "Create new secret key"
4. Скопируйте ключ (он больше не будет показан!)

### Шаг 6: Полная автоматизация через скрипт

**Создайте единый скрипт для настройки всей инфраструктуры:**

```bash
# Создайте скрипт полной настройки
cat > setup_google_infrastructure.sh << 'EOF'
#!/bin/bash

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Настройка Google Cloud инфраструктуры для PDF Data Extractor${NC}"
echo "=================================================================="

# Переменные
PROJECT_ID="ai-pdf-data-extractor"
SERVICE_ACCOUNT_NAME="pdf-extractor"
SERVICE_ACCOUNT_DISPLAY_NAME="PDF Data Extractor Service Account"
BILLING_ACCOUNT_ID=""

# Функция для вывода сообщений
log_info() {
    echo -e "${GREEN}ℹ️  $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Проверка установки gcloud
if ! command -v gcloud &> /dev/null; then
    log_error "gcloud CLI не установлен. Установите его с https://cloud.google.com/sdk/docs/install"
    exit 1
fi

log_info "gcloud CLI найден"

# Авторизация
log_info "Авторизация в Google Cloud..."
gcloud auth login

# Создание проекта
log_info "Создание проекта $PROJECT_ID..."
if gcloud projects describe $PROJECT_ID &> /dev/null; then
    log_warning "Проект $PROJECT_ID уже существует"
else
    gcloud projects create $PROJECT_ID --name="$PROJECT_ID"
    log_info "Проект $PROJECT_ID создан"
fi

# Установка проекта по умолчанию
gcloud config set project $PROJECT_ID

# Включение биллинга (если указан)
if [ ! -z "$BILLING_ACCOUNT_ID" ]; then
    log_info "Включение биллинга..."
    gcloud billing projects link $PROJECT_ID --billing-account=$BILLING_ACCOUNT_ID
fi

# Включение API
log_info "Включение необходимых API..."
gcloud services enable sheets.googleapis.com
gcloud services enable drive.googleapis.com
gcloud services enable cloudresourcemanager.googleapis.com

# Создание сервисного аккаунта
log_info "Создание сервисного аккаунта..."
if gcloud iam service-accounts describe $SERVICE_ACCOUNT_NAME@$PROJECT_ID.iam.gserviceaccount.com &> /dev/null; then
    log_warning "Сервисный аккаунт уже существует"
else
    gcloud iam service-accounts create $SERVICE_ACCOUNT_NAME \
        --display-name="$SERVICE_ACCOUNT_DISPLAY_NAME" \
        --description="Сервис для извлечения данных из PDF"
    log_info "Сервисный аккаунт создан"
fi

# Назначение ролей
log_info "Назначение ролей сервисному аккаунту..."
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SERVICE_ACCOUNT_NAME@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/editor"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SERVICE_ACCOUNT_NAME@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/sheets.admin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SERVICE_ACCOUNT_NAME@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/drive.admin"

# Создание ключей
log_info "Создание ключей сервисного аккаунта..."
if [ -f "credentials.json" ]; then
    log_warning "Файл credentials.json уже существует"
else
    gcloud iam service-accounts keys create credentials.json \
        --iam-account=$SERVICE_ACCOUNT_NAME@$PROJECT_ID.iam.gserviceaccount.com
    log_info "Ключи созданы в файле credentials.json"
fi

# Получение email сервисного аккаунта
SERVICE_ACCOUNT_EMAIL="$SERVICE_ACCOUNT_NAME@$PROJECT_ID.iam.gserviceaccount.com"

echo ""
log_info "Настройка завершена!"
echo "=================================================================="
echo "📧 Email сервисного аккаунта: $SERVICE_ACCOUNT_EMAIL"
echo "📁 Файл ключей: credentials.json"
echo "🆔 ID проекта: $PROJECT_ID"
echo ""
echo "Следующие шаги:"
echo "1. Создайте Google Sheets документ вручную"
echo "2. Поделитесь документом с email: $SERVICE_ACCOUNT_EMAIL"
echo "3. Создайте папки в Google Drive и поделитесь с тем же email"
echo "4. Обновите .env файл с полученными ID"
EOF

# Сделайте скрипт исполняемым
chmod +x setup_google_infrastructure.sh

# Запустите скрипт
# ./setup_google_infrastructure.sh
```

**Создайте скрипт для автоматического создания Google Sheets и Drive структуры:**

```bash
# Создайте скрипт для создания структуры
cat > create_google_structure.py << 'EOF'
#!/usr/bin/env python3
"""
Скрипт для автоматического создания структуры в Google Sheets и Drive
"""

import os
import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

def create_google_sheets_structure(credentials_file, spreadsheet_id=None):
    """Создает структуру листов в Google Sheets"""
    
    # Загрузите учетные данные
    credentials = service_account.Credentials.from_service_account_file(
        credentials_file,
        scopes=['https://www.googleapis.com/auth/spreadsheets']
    )
    
    # Создайте сервис
    service = build('sheets', 'v4', credentials=credentials)
    
    # Список листов для создания
    sheet_names = ['РП-1', 'РП-2', 'РП-3', 'РП-4', 'РП-5', 'РП-6', 'РП-7']
    
    if not spreadsheet_id:
        # Создайте новый документ
        spreadsheet_body = {
            'properties': {
                'title': 'PDF Data Extractor - Результаты'
            },
            'sheets': [{'properties': {'title': name}} for name in sheet_names]
        }
        
        spreadsheet = service.spreadsheets().create(
            body=spreadsheet_body,
            fields='spreadsheetId'
        ).execute()
        
        spreadsheet_id = spreadsheet.get('spreadsheetId')
        print(f"✅ Создан Google Sheets документ с ID: {spreadsheet_id}")
        print(f"📊 URL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit")
    else:
        # Добавьте листы в существующий документ
        requests = []
        for sheet_name in sheet_names:
            requests.append({
                'addSheet': {
                    'properties': {
                        'title': sheet_name
                    }
                }
            })
        
        if requests:
            body = {'requests': requests}
            try:
                result = service.spreadsheets().batchUpdate(
                    spreadsheetId=spreadsheet_id,
                    body=body
                ).execute()
                print(f"✅ Добавлено листов: {len(result.get('replies', []))}")
            except HttpError as e:
                print(f"⚠️  Некоторые листы уже существуют: {e}")
    
    return spreadsheet_id

def create_google_drive_structure(credentials_file):
    """Создает структуру папок в Google Drive"""
    
    # Загрузите учетные данные
    credentials = service_account.Credentials.from_service_account_file(
        credentials_file,
        scopes=['https://www.googleapis.com/auth/drive']
    )
    
    # Создайте сервис
    service = build('drive', 'v3', credentials=credentials)
    
    # Список папок для создания
    folder_names = ['РП-1', 'РП-2', 'РП-3', 'РП-4', 'РП-5', 'РП-6', 'РП-7']
    
    # Получите email сервисного аккаунта
    service_account_email = credentials.service_account_email
    
    created_folders = {}
    
    for folder_name in folder_names:
        # Проверьте, существует ли папка
        results = service.files().list(
            q=f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder'",
            fields="files(id, name)"
        ).execute()
        
        folders = results.get('files', [])
        
        if folders:
            folder_id = folders[0]['id']
            print(f"📁 Папка '{folder_name}' уже существует: {folder_id}")
        else:
            # Создайте папку
            folder_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            folder = service.files().create(
                body=folder_metadata,
                fields='id'
            ).execute()
            
            folder_id = folder.get('id')
            print(f"✅ Создана папка '{folder_name}' с ID: {folder_id}")
        
        created_folders[folder_name] = folder_id
        
        # Предоставьте доступ сервисному аккаунту (если еще не предоставлен)
        try:
            service.permissions().create(
                fileId=folder_id,
                body={
                    'type': 'user',
                    'role': 'writer',
                    'emailAddress': service_account_email
                }
            ).execute()
            print(f"🔐 Доступ к папке '{folder_name}' предоставлен")
        except HttpError as e:
            if 'already' in str(e).lower():
                print(f"🔐 Доступ к папке '{folder_name}' уже предоставлен")
            else:
                print(f"⚠️  Ошибка при предоставлении доступа к '{folder_name}': {e}")
    
    return created_folders

def main():
    """Основная функция"""
    credentials_file = 'credentials.json'
    
    if not os.path.exists(credentials_file):
        print("❌ Файл credentials.json не найден!")
        print("Сначала запустите setup_google_infrastructure.sh")
        return
    
    print("🚀 Создание структуры Google Sheets и Drive")
    print("=" * 50)
    
    # Создайте структуру Google Sheets
    print("\n📊 Настройка Google Sheets...")
    spreadsheet_id = create_google_sheets_structure(credentials_file)
    
    # Создайте структуру Google Drive
    print("\n📁 Настройка Google Drive...")
    folders = create_google_drive_structure(credentials_file)
    
    # Сохраните конфигурацию
    config = {
        'spreadsheet_id': spreadsheet_id,
        'folders': folders,
        'service_account_email': service_account.Credentials.from_service_account_file(
            credentials_file
        ).service_account_email
    }
    
    with open('google_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print("\n✅ Настройка завершена!")
    print("=" * 50)
    print(f"📊 Google Sheets ID: {spreadsheet_id}")
    print(f"📧 Email сервисного аккаунта: {config['service_account_email']}")
    print(f"📁 Созданные папки: {len(folders)}")
    print("\n📄 Конфигурация сохранена в google_config.json")
    
    print("\n🔧 Обновите ваш .env файл:")
    print(f"GOOGLE_SHEETS_ID={spreadsheet_id}")
    print(f"# Папки Drive (опционально):")
    for name, folder_id in folders.items():
        print(f"# {name}: {folder_id}")

if __name__ == "__main__":
    main()
EOF

# Запустите скрипт
# python create_google_structure.py
```

### Шаг 7: Настройка переменных окружения

**Автоматическое создание .env файла:**

```bash
# Создайте скрипт для автоматического создания .env
cat > create_env_file.py << 'EOF'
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
        print("Сначала запустите setup_google_infrastructure.sh")
        return
    
    if not os.path.exists('google_config.json'):
        print("❌ Файл google_config.json не найден!")
        print("Сначала запустите create_google_structure.py")
        return
    
    # Загрузите конфигурацию Google
    with open('google_config.json', 'r') as f:
        google_config = json.load(f)
    
    # Получите OpenAI API ключ
    openai_key = getpass.getpass("Введите ваш OpenAI API ключ: ")
    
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
    
    print("✅ Файл .env создан успешно!")
    print("\n📋 Содержимое .env:")
    print("-" * 30)
    print(env_content)

if __name__ == "__main__":
    create_env_file()
EOF

# Запустите скрипт
# python create_env_file.py
```

**Ручное создание .env файла:**
```bash
cp .env.template .env
```

**Отредактируйте `.env`:**
```env
# Google API Credentials
GOOGLE_APPLICATION_CREDENTIALS=./credentials.json
GOOGLE_SHEETS_ID=your_spreadsheet_id_from_google_config.json

# OpenAI API (для CrewAI)
OPENAI_API_KEY=sk-your-openai-api-key-here

# Настройки проекта
PROJECT_ROOT=./pdfextractor
PDF_FOLDERS_BASE_PATH=./PDF_FOLDERS
```

### Шаг 8: Тестирование системы

```bash
python test_system.py
```

Ожидаемый результат:
```
🧪 Запуск полного тестирования системы
==================================================

📋 Тест 1: Проверка конфигурации
------------------------------
✅ Конфигурация корректна

🔗 Тест 2: Проверка Google интеграции
------------------------------
✅ Google Sheets подключен. Найдено листов: 3
   Листы: РП-1, РП-2, РП-3
✅ Google Drive подключен

🔄 Тест 3: Проверка обработки данных
------------------------------
✅ Обработка данных работает корректно
   Обработано записей: 2
   Валидных записей: 2
✅ Специальная обработка доставки работает

📄 Тест 4: Проверка PDF инструментов
------------------------------
✅ PDF инструменты инициализированы
✅ OCR инструменты инициализированы

📊 Результаты тестирования
==================================================
Конфигурация: ✅ ПРОЙДЕН
Google интеграция: ✅ ПРОЙДЕН
Обработка данных: ✅ ПРОЙДЕН
PDF инструменты: ✅ ПРОЙДЕН

🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ!
```

### Шаг 9: Запуск системы

```bash
python main.py
```

## 🔧 Устранение проблем

### Проблема: Ошибка авторизации Google
```
❌ Ошибка при подключении к Google: 403 Forbidden
```

**Решения:**
1. Проверьте, что API включены в Google Cloud Console
2. Убедитесь, что сервисный аккаунт имеет права доступа
3. Проверьте корректность файла credentials.json

### Проблема: OpenAI API ошибка
```
❌ Ошибка CrewAI: Invalid API key
```

**Решения:**
1. Проверьте корректность OPENAI_API_KEY
2. Убедитесь, что у вас есть доступ к GPT-4
3. Проверьте баланс аккаунта

### Проблема: Файлы не найдены
```
❌ PDF файлы не найдены в папке 'РП-1'
```

**Решения:**
1. Проверьте названия папок в Google Drive
2. Убедитесь, что папки доступны сервисному аккаунту
3. Проверьте, что файлы имеют расширение .pdf

### Проблема: Ошибка формата member в gcloud
```
❌ ERROR: Policy members must be of the form "<type>:<value>"
```

**Причина:** В команде `gcloud projects add-iam-policy-binding` отсутствует префикс `serviceAccount:` перед email адресом.

**Правильная команда:**
```bash
# ❌ Неправильно (без префикса serviceAccount:)
gcloud projects add-iam-policy-binding ai-pdf-data-extractor \
    --member="pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com" \
    --role="roles/editor"

# ✅ Правильно (с префиксом serviceAccount:)
gcloud projects add-iam-policy-binding ai-pdf-data-extractor \
    --member="serviceAccount:pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com" \
    --role="roles/editor"
```

**Исправленные команды для вашего проекта:**
```bash
# Назначение роли Editor (основная роль)
gcloud projects add-iam-policy-binding ai-pdf-data-extractor \
    --member="serviceAccount:pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com" \
    --role="roles/editor"

# Дополнительные роли (если нужны)
gcloud projects add-iam-policy-binding ai-pdf-data-extractor \
    --member="serviceAccount:pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com" \
    --role="roles/storage.objectViewer"

# Создание ключей (исправленная команда)
gcloud iam service-accounts keys create credentials.json \
    --iam-account=pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com
```

## 🔧 Автоматическое исправление проблем настройки

**Если у вас возникли проблемы с настройкой Google Cloud, используйте автоматический скрипт исправления:**

```bash
# Запустите скрипт диагностики и исправления
python fix_setup.py
```

Этот скрипт автоматически:
- Проверит текущий проект
- Создаст сервисный аккаунт (если не существует)
- Назначит правильные роли
- Создаст файл credentials.json

## 🔧 Завершение настройки для вашего проекта

**Исходя из вашего терминала, выполните следующие команды для завершения настройки:**

```bash
# 1. Проверьте текущий проект
gcloud config get-value project

# 2. Убедитесь, что вы работаете с правильным проектом
gcloud config set project ai-pdf-data-extractor

# 3. Проверьте существование сервисного аккаунта
gcloud iam service-accounts list --filter="email:pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com"

# 4. Назначьте роль Editor (основная роль для доступа к ресурсам)
gcloud projects add-iam-policy-binding ai-pdf-data-extractor \
    --member="serviceAccount:pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com" \
    --role="roles/editor"

# 5. Создайте ключи сервисного аккаунта
gcloud iam service-accounts keys create credentials.json \
    --iam-account=pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com

# 6. Проверьте создание файла
ls -la credentials.json

# 7. Получите email сервисного аккаунта
echo "Email сервисного аккаунта: pdf-extractor@ai-pdf-data-extractor.iam.gserviceaccount.com"
```

**Теперь вы можете продолжить с созданием Google Sheets и Drive структуры:**

```bash
# 5. Создайте структуру Google Sheets и Drive
python create_google_structure.py

# 6. Создайте .env файл
python create_env_file.py

# 7. Протестируйте систему
python test_system.py

# 8. Запустите систему
python main.py
```

## 📞 Поддержка

Если у вас возникли проблемы:

1. **Проверьте логи:** `tail -f pdf_extractor.log`
2. **Запустите тесты:** `python test_system.py`
3. **Проверьте конфигурацию:** `python utils.py`

## 🚀 Быстрый старт (автоматизированная настройка)

**Для опытных пользователей - полная автоматизация:**

```bash
# 1. Клонируйте проект и установите зависимости
git clone <your-repo>
cd pdfextractor
pip install -r requirements.txt

# 2. Установите gcloud CLI (если не установлен)
# https://cloud.google.com/sdk/docs/install

# 3. Запустите автоматическую настройку Google Cloud
./setup_google_infrastructure.sh

# 4. Создайте структуру Google Sheets и Drive
python create_google_structure.py

# 5. Создайте .env файл автоматически
python create_env_file.py

# 6. Протестируйте систему
python test_system.py

# 7. Запустите систему
python main.py
```

**Всего 7 команд для полной настройки!** ⚡

**Если возникли проблемы с Google Cloud настройкой:**
```bash
# Быстрое исправление проблем
python fix_setup.py
```

## 📋 Альтернативные способы настройки

### Вариант 1: Полная автоматизация (рекомендуется)
- Используйте скрипты автоматизации
- Минимум ручных действий
- Автоматическое создание всех ресурсов

### Вариант 2: Гибридный подход
- Google Cloud настройка через gcloud CLI
- Google Sheets и Drive через веб-интерфейс
- Ручная настройка .env файла

### Вариант 3: Полностью ручная настройка
- Все через веб-интерфейс Google Cloud Console
- Ручное создание всех ресурсов
- Подходит для изучения процесса

## 🔧 Полезные команды для отладки

```bash
# Проверка статуса Google Cloud
gcloud config list
gcloud projects list
gcloud services list --enabled

# Проверка сервисного аккаунта
gcloud iam service-accounts list
gcloud projects get-iam-policy ai-pdf-data-extractor

# Проверка файлов проекта
ls -la credentials.json google_config.json .env

# Тестирование отдельных компонентов
python -c "from google_integration import GoogleSheetsManager; print('Google Sheets OK')"
python -c "from crew_agents import PDFDataExtractionCrew; print('CrewAI OK')"
```

## 🆘 Экстренное восстановление

**Если что-то пошло не так:**

```bash
# Очистка и повторная настройка
rm -f credentials.json google_config.json .env token.json
gcloud auth revoke --all
./setup_google_infrastructure.sh
python create_google_structure.py
python create_env_file.py
```

## ✅ Контрольный список

### Автоматизированная настройка:
- [ ] Python 3.8+ установлен
- [ ] gcloud CLI установлен
- [ ] Зависимости установлены (`pip install -r requirements.txt`)
- [ ] Скрипт `setup_google_infrastructure.sh` выполнен
- [ ] Скрипт `create_google_structure.py` выполнен
- [ ] Скрипт `create_env_file.py` выполнен
- [ ] Тесты пройдены (`python test_system.py`)
- [ ] Система запущена (`python main.py`)

### Ручная настройка:
- [ ] Python 3.8+ установлен
- [ ] Зависимости установлены (`pip install -r requirements.txt`)
- [ ] Google Cloud проект создан
- [ ] Google Sheets API включен
- [ ] Google Drive API включен
- [ ] Сервисный аккаунт создан
- [ ] JSON ключи скачаны
- [ ] Google Sheets документ создан
- [ ] Доступ к Sheets предоставлен
- [ ] Папки в Google Drive созданы
- [ ] PDF файлы загружены
- [ ] Доступ к Drive предоставлен
- [ ] OpenAI API ключ получен
- [ ] Файл .env настроен
- [ ] Тесты пройдены
- [ ] Система запущена

**После выполнения всех пунктов система готова к работе!** 🎉

## 📞 Поддержка и помощь

**Если возникли проблемы:**

1. **Проверьте логи:** `tail -f pdf_extractor.log`
2. **Запустите тесты:** `python test_system.py`
3. **Проверьте конфигурацию:** `python utils.py`
4. **Используйте экстренное восстановление** (см. выше)

**Полезные ссылки:**
- [Google Cloud SDK Documentation](https://cloud.google.com/sdk/docs)
- [Google Sheets API Documentation](https://developers.google.com/sheets/api)
- [Google Drive API Documentation](https://developers.google.com/drive/api)
- [CrewAI Documentation](https://docs.crewai.com/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
