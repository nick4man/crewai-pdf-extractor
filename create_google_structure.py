#!/usr/bin/env python3
"""
Скрипт для автоматического создания структуры в Google Sheets и Drive
"""

import os
import json
import argparse
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

def create_google_sheets_structure(credentials_file, spreadsheet_id=None):
    """Создает структуру листов в Google Sheets"""
    
    # Загрузите учетные данные с расширенными правами
    credentials = service_account.Credentials.from_service_account_file(
        credentials_file,
        scopes=[
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive',
            'https://www.googleapis.com/auth/drive.file'
        ]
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
    
    # Загрузите учетные данные с расширенными правами
    credentials = service_account.Credentials.from_service_account_file(
        credentials_file,
        scopes=[
            'https://www.googleapis.com/auth/drive',
            'https://www.googleapis.com/auth/drive.file',
            'https://www.googleapis.com/auth/spreadsheets'
        ]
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
    parser = argparse.ArgumentParser(description='Создание структуры Google Sheets и Drive')
    parser.add_argument('--spreadsheet-id', help='ID существующего Google Sheets документа')
    args = parser.parse_args()
    
    credentials_file = 'credentials.json'
    
    if not os.path.exists(credentials_file):
        print("❌ Файл credentials.json не найден!")
        print("Сначала запустите fix_setup.py или настройте Google Cloud вручную")
        return
    
    print("🚀 Создание структуры Google Sheets и Drive")
    print("=" * 50)
    
    try:
        # Создайте структуру Google Sheets
        print("\n📊 Настройка Google Sheets...")
        spreadsheet_id = create_google_sheets_structure(credentials_file, args.spreadsheet_id)
        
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
            
    except Exception as e:
        print(f"❌ Ошибка при создании структуры: {str(e)}")
        print("\n🔧 Возможные решения:")
        print("1. Убедитесь, что файл credentials.json существует и корректен")
        print("2. Проверьте, что сервисный аккаунт имеет необходимые права")
        print("3. Запустите fix_setup.py для исправления проблем")
        print("\n🔄 Альтернативное решение:")
        print("Создайте Google Sheets документ вручную и предоставьте доступ сервисному аккаунту")
        print("Затем запустите скрипт с ID документа:")
        print("python create_google_structure.py --spreadsheet-id YOUR_SPREADSHEET_ID")

if __name__ == "__main__":
    main()
