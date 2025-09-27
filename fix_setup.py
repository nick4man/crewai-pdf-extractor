#!/usr/bin/env python3
"""
Скрипт для диагностики и исправления проблем настройки Google Cloud
"""

import subprocess
import json
import os

def run_command(command):
    """Выполняет команду и возвращает результат"""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def check_project():
    """Проверяет текущий проект"""
    print("🔍 Проверка текущего проекта...")
    success, stdout, stderr = run_command("gcloud config get project")
    
    if success:
        project_id = stdout.strip()
        print(f"✅ Текущий проект: {project_id}")
        return project_id
    else:
        print(f"❌ Ошибка получения проекта: {stderr}")
        return None

def check_service_account(project_id):
    """Проверяет существование сервисного аккаунта"""
    print(f"\n🔍 Проверка сервисного аккаунта в проекте {project_id}...")
    
    success, stdout, stderr = run_command("gcloud iam service-accounts list")
    
    if success:
        lines = stdout.strip().split('\n')
        for line in lines:
            if 'pdf-extractor' in line and project_id in line:
                print(f"✅ Сервисный аккаунт найден: {line}")
                return True
        
        print("❌ Сервисный аккаунт pdf-extractor не найден")
        return False
    else:
        print(f"❌ Ошибка при проверке сервисных аккаунтов: {stderr}")
        return False

def create_service_account(project_id):
    """Создает сервисный аккаунт"""
    print(f"\n🔧 Создание сервисного аккаунта в проекте {project_id}...")
    
    command = f"""gcloud iam service-accounts create pdf-extractor \
        --display-name="PDF Data Extractor Service Account" \
        --description="Сервис для извлечения данных из PDF" \
        --project={project_id}"""
    
    success, stdout, stderr = run_command(command)
    
    if success:
        print("✅ Сервисный аккаунт создан успешно")
        return True
    else:
        print(f"❌ Ошибка создания сервисного аккаунта: {stderr}")
        return False

def assign_role(project_id):
    """Назначает роли сервисному аккаунту"""
    print(f"\n🔧 Назначение ролей сервисному аккаунту...")
    
    service_account_email = f"pdf-extractor@{project_id}.iam.gserviceaccount.com"
    
    # Основная роль Editor
    command = f"""gcloud projects add-iam-policy-binding {project_id} \
        --member="serviceAccount:{service_account_email}" \
        --role="roles/editor" """
    
    success, stdout, stderr = run_command(command)
    
    if success:
        print("✅ Роль Editor назначена успешно")
    else:
        print(f"❌ Ошибка назначения роли Editor: {stderr}")
        return False
    
    # Дополнительные роли для Google Sheets и Drive
    additional_roles = [
        "roles/storage.objectViewer",
        "roles/serviceusage.serviceUsageConsumer"
    ]
    
    for role in additional_roles:
        command = f"""gcloud projects add-iam-policy-binding {project_id} \
            --member="serviceAccount:{service_account_email}" \
            --role="{role}" """
        
        success, stdout, stderr = run_command(command)
        
        if success:
            print(f"✅ Роль {role} назначена успешно")
        else:
            print(f"⚠️  Предупреждение: не удалось назначить роль {role}: {stderr}")
    
    return True

def create_credentials(project_id):
    """Создает файл ключей сервисного аккаунта"""
    print(f"\n🔧 Создание файла ключей...")
    
    service_account_email = f"pdf-extractor@{project_id}.iam.gserviceaccount.com"
    command = f"gcloud iam service-accounts keys create credentials.json --iam-account={service_account_email}"
    
    success, stdout, stderr = run_command(command)
    
    if success:
        if os.path.exists("credentials.json"):
            print("✅ Файл credentials.json создан успешно")
            return True
        else:
            print("❌ Файл credentials.json не создан")
            return False
    else:
        print(f"❌ Ошибка создания ключей: {stderr}")
        return False

def main():
    """Основная функция диагностики и исправления"""
    print("🚀 Диагностика и исправление настройки Google Cloud")
    print("=" * 60)
    
    # 1. Проверяем текущий проект
    project_id = check_project()
    if not project_id:
        print("\n❌ Не удалось определить проект. Убедитесь, что gcloud настроен.")
        return
    
    # 2. Проверяем сервисный аккаунт
    if not check_service_account(project_id):
        print(f"\n🔧 Создаем сервисный аккаунт...")
        if not create_service_account(project_id):
            print("❌ Не удалось создать сервисный аккаунт")
            return
    
    # 3. Назначаем роль
    if not assign_role(project_id):
        print("❌ Не удалось назначить роль")
        return
    
    # 4. Создаем ключи
    if not create_credentials(project_id):
        print("❌ Не удалось создать ключи")
        return
    
    print("\n🎉 Настройка Google Cloud завершена успешно!")
    print("=" * 60)
    print(f"📧 Email сервисного аккаунта: pdf-extractor@{project_id}.iam.gserviceaccount.com")
    print("📁 Файл ключей: credentials.json")
    print(f"🆔 ID проекта: {project_id}")
    
    print("\n📋 Следующие шаги:")
    print("1. python create_google_structure.py")
    print("2. python create_env_file.py")
    print("3. python test_system.py")
    print("4. python main.py")

if __name__ == "__main__":
    main()
