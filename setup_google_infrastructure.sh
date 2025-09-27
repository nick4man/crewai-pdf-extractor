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
echo "1. python create_google_structure.py  # Создание структуры Sheets и Drive"
echo "2. python create_env_file.py         # Создание .env файла"
echo "3. python test_system.py             # Тестирование системы"
echo "4. python main.py                    # Запуск системы"
