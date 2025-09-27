"""
Модуль для работы с Google сервисами (Drive и Sheets)
"""

import os
from typing import List, Dict, Any, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pandas as pd
from pathlib import Path

class GoogleAuthManager:
    """Менеджер авторизации Google"""
    
    # Области доступа
    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    
    def __init__(self, config):
        self.config = config
        self.credentials = None
        
    def authenticate(self):
        """Выполняет авторизацию в Google"""
        creds = None
        token_file = 'token.json'
        
        # Проверяем существующий токен
        if os.path.exists(token_file):
            creds = Credentials.from_authorized_user_file(token_file, self.SCOPES)
        
        # Если нет валидных учетных данных, запрашиваем авторизацию
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not self.config.GOOGLE_APPLICATION_CREDENTIALS:
                    raise ValueError("GOOGLE_APPLICATION_CREDENTIALS не установлен")
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.config.GOOGLE_APPLICATION_CREDENTIALS, 
                    self.SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Сохраняем учетные данные для следующего запуска
            with open(token_file, 'w') as token:
                token.write(creds.to_json())
        
        self.credentials = creds
        return creds

class GoogleSheetsManager:
    """Менеджер для работы с Google Sheets"""
    
    def __init__(self, config):
        self.config = config
        self.auth_manager = GoogleAuthManager(config)
        self.credentials = self.auth_manager.authenticate()
        self.service = build('sheets', 'v4', credentials=self.credentials)
        self.sheets_id = config.GOOGLE_SHEETS_ID
    
    def get_sheet_names(self) -> List[str]:
        """Получает список названий листов"""
        try:
            spreadsheet = self.service.spreadsheets().get(
                spreadsheetId=self.sheets_id
            ).execute()
            
            sheet_names = []
            for sheet in spreadsheet.get('sheets', []):
                sheet_name = sheet['properties']['title']
                # Пропускаем служебные листы
                if not sheet_name.startswith('_'):
                    sheet_names.append(sheet_name)
            
            return sheet_names
            
        except HttpError as error:
            print(f"Ошибка при получении листов: {error}")
            return []
    
    def read_sheet_data(self, sheet_name: str, range_name: str = None) -> List[List[str]]:
        """Читает данные из указанного листа"""
        try:
            if not range_name:
                range_name = f"{sheet_name}!A:Z"
            
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.sheets_id,
                range=range_name
            ).execute()
            
            return result.get('values', [])
            
        except HttpError as error:
            print(f"Ошибка при чтении данных листа {sheet_name}: {error}")
            return []
    
    def write_sheet_data(self, sheet_name: str, data: List[List[str]], 
                        start_cell: str = 'A1') -> bool:
        """Записывает данные в указанный лист"""
        try:
            range_name = f"{sheet_name}!{start_cell}"
            
            body = {
                'values': data
            }
            
            result = self.service.spreadsheets().values().update(
                spreadsheetId=self.sheets_id,
                range=range_name,
                valueInputOption='RAW',
                body=body
            ).execute()
            
            print(f"Данные записаны в {range_name}: {result.get('updatedCells')} ячеек")
            return True
            
        except HttpError as error:
            print(f"Ошибка при записи данных в лист {sheet_name}: {error}")
            return False
    
    def create_sheet(self, sheet_name: str) -> bool:
        """Создает новый лист"""
        try:
            request_body = {
                'requests': [{
                    'addSheet': {
                        'properties': {
                            'title': sheet_name
                        }
                    }
                }]
            }
            
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.sheets_id,
                body=request_body
            ).execute()
            
            print(f"Лист '{sheet_name}' создан успешно")
            return True
            
        except HttpError as error:
            print(f"Ошибка при создании листа {sheet_name}: {error}")
            return False

class GoogleDriveManager:
    """Менеджер для работы с Google Drive"""
    
    def __init__(self, config):
        self.config = config
        self.auth_manager = GoogleAuthManager(config)
        self.credentials = self.auth_manager.authenticate()
        self.service = build('drive', 'v3', credentials=self.credentials)
    
    def list_files_in_folder(self, folder_id: str, file_extension: str = '.pdf') -> List[Dict[str, Any]]:
        """Получает список файлов в указанной папке"""
        try:
            query = f"'{folder_id}' in parents and mimeType='application/pdf'"
            
            results = self.service.files().list(
                q=query,
                fields="nextPageToken, files(id, name, mimeType, size, createdTime)"
            ).execute()
            
            files = results.get('files', [])
            return files
            
        except HttpError as error:
            print(f"Ошибка при получении списка файлов: {error}")
            return []
    
    def download_file(self, file_id: str, file_name: str, save_path: str) -> bool:
        """Скачивает файл с Google Drive"""
        try:
            # Создаем директорию если не существует
            Path(save_path).parent.mkdir(parents=True, exist_ok=True)
            
            request = self.service.files().get_media(fileId=file_id)
            
            with open(save_path, 'wb') as file:
                file.write(request.execute())
            
            print(f"Файл {file_name} скачан в {save_path}")
            return True
            
        except HttpError as error:
            print(f"Ошибка при скачивании файла {file_name}: {error}")
            return False
    
    def find_folder_by_name(self, folder_name: str, parent_id: str = None) -> Optional[str]:
        """Находит папку по имени"""
        try:
            query = f"mimeType='application/vnd.google-apps.folder' and name='{folder_name}'"
            if parent_id:
                query += f" and '{parent_id}' in parents"
            
            results = self.service.files().list(
                q=query,
                fields="files(id, name)"
            ).execute()
            
            folders = results.get('files', [])
            if folders:
                return folders[0]['id']
            
            return None
            
        except HttpError as error:
            print(f"Ошибка при поиске папки {folder_name}: {error}")
            return None
