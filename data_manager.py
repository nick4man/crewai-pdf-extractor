"""
Модуль для управления данными и интеграции с Google Sheets
"""

import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime
import json

from config import Config
from data_processor import DataProcessor
from google_integration import GoogleSheetsManager

class DataManager:
    """Менеджер данных для работы с извлеченной информацией"""
    
    def __init__(self, config: Config, sheets_manager: GoogleSheetsManager):
        self.config = config
        self.sheets_manager = sheets_manager
        self.data_processor = DataProcessor()
        
    def save_extracted_data(self, sheet_name: str, data: List[Dict[str, Any]], 
                          create_summary: bool = True) -> bool:
        """Сохраняет извлеченные данные в Google Sheets"""
        try:
            if not data:
                print(f"❌ Нет данных для сохранения из листа '{sheet_name}'")
                return False
            
            # Обрабатываем данные
            print(f"🔄 Обработка {len(data)} записей...")
            processed_data = self.data_processor.process_extracted_data(data)
            
            # Валидируем данные
            validated_data = self.data_processor.validate_data(processed_data)
            print(f"✅ Валидировано {len(validated_data)} записей")
            
            if not validated_data:
                print(f"❌ Нет валидных данных для сохранения")
                return False
            
            # Создаем лист для результатов
            result_sheet_name = f"{sheet_name}_результат"
            success = self._create_result_sheet(result_sheet_name, validated_data)
            
            # Создаем сводный отчет если нужно
            if create_summary and success:
                summary = self.data_processor.create_summary_report(validated_data)
                self._create_summary_sheet(f"{sheet_name}_сводка", summary, sheet_name)
            
            return success
            
        except Exception as e:
            print(f"❌ Ошибка при сохранении данных: {str(e)}")
            return False
    
    def _create_result_sheet(self, sheet_name: str, data: List[Dict[str, Any]]) -> bool:
        """Создает лист с результатами извлечения"""
        try:
            # Создаем новый лист
            if not self.sheets_manager.create_sheet(sheet_name):
                print(f"❌ Не удалось создать лист '{sheet_name}'")
                return False
            
            # Подготавливаем данные для записи
            headers = self.config.INVOICE_COLUMNS
            sheet_data = [headers]
            
            for row in data:
                sheet_row = []
                for col in headers:
                    value = row.get(col, '')
                    # Форматируем числовые значения
                    if col in ['Кол-во', 'Общая стоимость', 'Цена за ед.'] and value is not None:
                        try:
                            sheet_row.append(str(float(value)))
                        except (TypeError, ValueError):
                            sheet_row.append(str(value))
                    else:
                        sheet_row.append(str(value))
                sheet_data.append(sheet_row)
            
            # Записываем данные
            success = self.sheets_manager.write_sheet_data(sheet_name, sheet_data)
            
            if success:
                print(f"✅ Данные записаны в лист '{sheet_name}' ({len(data)} записей)")
            
            return success
            
        except Exception as e:
            print(f"❌ Ошибка при создании листа результатов: {str(e)}")
            return False
    
    def _create_summary_sheet(self, sheet_name: str, summary: Dict[str, Any], 
                            source_sheet: str) -> bool:
        """Создает лист со сводным отчетом"""
        try:
            # Создаем новый лист
            if not self.sheets_manager.create_sheet(sheet_name):
                print(f"❌ Не удалось создать лист сводки '{sheet_name}'")
                return False
            
            # Подготавливаем данные сводки
            sheet_data = [
                ['Сводный отчет по извлеченным данным'],
                [''],
                ['Источник данных:', source_sheet],
                ['Дата создания отчета:', datetime.now().strftime('%d.%m.%Y %H:%M')],
                [''],
                ['Общая статистика:'],
                ['Всего записей:', str(summary.get('total_items', 0))],
                ['Общая стоимость:', str(summary.get('total_cost', 0))],
                ['Уникальных материалов:', str(summary.get('unique_materials', 0))],
                ['Уникальных документов:', str(summary.get('unique_documents', 0))],
                [''],
                ['Временной диапазон:'],
                ['Дата начала:', str(summary.get('date_range', {}).get('min', 'Не указано'))],
                ['Дата окончания:', str(summary.get('date_range', {}).get('max', 'Не указано'))],
                [''],
                ['Примечания:'],
                ['- Стоимость указана с НДС'],
                ['- Доставка имеет количество 1 и единицу измерения "шт"'],
                ['- Цена за единицу рассчитана как общая стоимость / количество']
            ]
            
            # Записываем сводку
            success = self.sheets_manager.write_sheet_data(sheet_name, sheet_data)
            
            if success:
                print(f"✅ Сводка создана в листе '{sheet_name}'")
            
            return success
            
        except Exception as e:
            print(f"❌ Ошибка при создании сводки: {str(e)}")
            return False
    
    def merge_data_from_multiple_sheets(self, sheet_names: List[str]) -> bool:
        """Объединяет данные из нескольких листов в один"""
        try:
            all_data = []
            
            for sheet_name in sheet_names:
                print(f"📊 Загрузка данных из листа '{sheet_name}_результат'...")
                
                # Читаем данные из листа результатов
                sheet_data = self.sheets_manager.read_sheet_data(f"{sheet_name}_результат")
                
                if len(sheet_data) > 1:  # Есть заголовок + данные
                    headers = sheet_data[0]
                    data_rows = sheet_data[1:]
                    
                    # Конвертируем в словари
                    for row in data_rows:
                        if len(row) == len(headers):
                            item = dict(zip(headers, row))
                            all_data.append(item)
            
            if not all_data:
                print("❌ Нет данных для объединения")
                return False
            
            print(f"📋 Объединено {len(all_data)} записей из {len(sheet_names)} листов")
            
            # Сохраняем объединенные данные
            return self._create_result_sheet("Объединенные_данные", all_data)
            
        except Exception as e:
            print(f"❌ Ошибка при объединении данных: {str(e)}")
            return False
    
    def export_to_excel(self, sheet_names: List[str], filename: str = None) -> bool:
        """Экспортирует данные в Excel файл"""
        try:
            if not filename:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"extracted_data_{timestamp}.xlsx"
            
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                # Экспортируем каждый лист
                for sheet_name in sheet_names:
                    result_sheet = f"{sheet_name}_результат"
                    summary_sheet = f"{sheet_name}_сводка"
                    
                    # Данные результатов
                    sheet_data = self.sheets_manager.read_sheet_data(result_sheet)
                    if sheet_data:
                        df_results = pd.DataFrame(sheet_data[1:], columns=sheet_data[0])
                        df_results.to_excel(writer, sheet_name=result_sheet[:31], index=False)
                    
                    # Сводка
                    summary_data = self.sheets_manager.read_sheet_data(summary_sheet)
                    if summary_data:
                        df_summary = pd.DataFrame(summary_data)
                        df_summary.to_excel(writer, sheet_name=f"{sheet_name}_сводка"[:31], index=False, header=False)
            
            print(f"✅ Данные экспортированы в файл '{filename}'")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка при экспорте в Excel: {str(e)}")
            return False
    
    def get_processing_statistics(self) -> Dict[str, Any]:
        """Получает статистику обработки"""
        try:
            sheet_names = self.sheets_manager.get_sheet_names()
            stats = {
                'total_sheets': len(sheet_names),
                'processed_sheets': [],
                'total_records': 0,
                'last_processed': None
            }
            
            for sheet_name in sheet_names:
                if sheet_name.endswith('_результат'):
                    result_data = self.sheets_manager.read_sheet_data(sheet_name)
                    record_count = len(result_data) - 1 if len(result_data) > 1 else 0
                    
                    stats['processed_sheets'].append({
                        'name': sheet_name,
                        'records': record_count
                    })
                    stats['total_records'] += record_count
            
            return stats
            
        except Exception as e:
            print(f"❌ Ошибка при получении статистики: {str(e)}")
            return {}
