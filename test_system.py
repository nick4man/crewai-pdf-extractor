"""
Модуль для тестирования системы извлечения данных из PDF
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any

# Добавляем путь к проекту
sys.path.append(str(Path(__file__).parent))

from config import Config
from utils import validate_environment, print_validation_report, setup_logging
from google_integration import GoogleSheetsManager, GoogleDriveManager
from data_processor import DataProcessor

class SystemTester:
    """Класс для тестирования системы"""
    
    def __init__(self):
        self.config = Config()
        setup_logging()
        
    def run_full_test(self) -> Dict[str, Any]:
        """Запускает полное тестирование системы"""
        print("🧪 Запуск полного тестирования системы")
        print("=" * 50)
        
        test_results = {}
        
        # Тест 1: Проверка конфигурации
        test_results['config_test'] = self._test_configuration()
        
        # Тест 2: Проверка Google интеграции
        test_results['google_test'] = self._test_google_integration()
        
        # Тест 3: Проверка обработки данных
        test_results['data_processing_test'] = self._test_data_processing()
        
        # Тест 4: Проверка PDF инструментов
        test_results['pdf_tools_test'] = self._test_pdf_tools()
        
        # Итоговый результат
        all_passed = all(test_results.values())
        test_results['overall_result'] = all_passed
        
        self._print_test_results(test_results)
        
        return test_results
    
    def _test_configuration(self) -> bool:
        """Тестирует конфигурацию"""
        print("\n📋 Тест 1: Проверка конфигурации")
        print("-" * 30)
        
        try:
            validation = validate_environment()
            
            required_tests = [
                'env_GOOGLE_SHEETS_ID',
                'env_OPENAI_API_KEY'
            ]
            
            # Проверяем обязательные переменные
            config_ok = all(validation.get(test, False) for test in required_tests)
            
            if config_ok:
                print("✅ Конфигурация корректна")
            else:
                print("❌ Проблемы с конфигурацией")
                print_validation_report(validation)
            
            return config_ok
            
        except Exception as e:
            print(f"❌ Ошибка при проверке конфигурации: {str(e)}")
            return False
    
    def _test_google_integration(self) -> bool:
        """Тестирует интеграцию с Google"""
        print("\n🔗 Тест 2: Проверка Google интеграции")
        print("-" * 30)
        
        try:
            # Тестируем Sheets
            sheets_manager = GoogleSheetsManager(self.config)
            sheet_names = sheets_manager.get_sheet_names()
            
            if sheet_names:
                print(f"✅ Google Sheets подключен. Найдено листов: {len(sheet_names)}")
                print(f"   Листы: {', '.join(sheet_names[:3])}{'...' if len(sheet_names) > 3 else ''}")
            else:
                print("⚠️ Google Sheets подключен, но листы не найдены")
            
            # Тестируем Drive
            drive_manager = GoogleDriveManager(self.config)
            print("✅ Google Drive подключен")
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка при подключении к Google: {str(e)}")
            return False
    
    def _test_data_processing(self) -> bool:
        """Тестирует обработку данных"""
        print("\n🔄 Тест 3: Проверка обработки данных")
        print("-" * 30)
        
        try:
            processor = DataProcessor()
            
            # Тестовые данные
            test_data = [
                {
                    'document_number': 'ТД-8756',
                    'date': '10.09.2025',
                    'material': 'Арматура А500С 16',
                    'quantity': '16,449 тн',
                    'cost': '830674,44'
                },
                {
                    'document_number': 'ТД-87564',
                    'date': '10.09.2025',
                    'material': 'Доставка',
                    'quantity': '1 шт',
                    'cost': '5000'
                }
            ]
            
            # Обрабатываем данные
            processed = processor.process_extracted_data(test_data)
            validated = processor.validate_data(processed)
            
            if len(validated) == 2:
                print("✅ Обработка данных работает корректно")
                print(f"   Обработано записей: {len(processed)}")
                print(f"   Валидных записей: {len(validated)}")
                
                # Проверяем специальный случай с доставкой
                delivery_item = next((item for item in validated if 'доставка' in item.get('Материал', '').lower()), None)
                if delivery_item and delivery_item.get('Кол-во') == 1 and delivery_item.get('Ед-изм') == 'шт':
                    print("✅ Специальная обработка доставки работает")
                
                return True
            else:
                print("❌ Проблемы с обработкой данных")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка при тестировании обработки данных: {str(e)}")
            return False
    
    def _test_pdf_tools(self) -> bool:
        """Тестирует PDF инструменты"""
        print("\n📄 Тест 4: Проверка PDF инструментов")
        print("-" * 30)
        
        try:
            from crewai_tools_pdf import PDFSearchTool
            from crewai_tools_ocr import OCRTool
            
            # Проверяем доступность инструментов
            pdf_tool = PDFSearchTool()
            ocr_tool = OCRTool()
            
            print("✅ PDF инструменты инициализированы")
            print("✅ OCR инструменты инициализированы")
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка при инициализации PDF инструментов: {str(e)}")
            return False
    
    def _print_test_results(self, results: Dict[str, Any]) -> None:
        """Выводит результаты тестирования"""
        print("\n📊 Результаты тестирования")
        print("=" * 50)
        
        test_names = {
            'config_test': 'Конфигурация',
            'google_test': 'Google интеграция',
            'data_processing_test': 'Обработка данных',
            'pdf_tools_test': 'PDF инструменты'
        }
        
        for key, name in test_names.items():
            status = "✅ ПРОЙДЕН" if results.get(key, False) else "❌ НЕ ПРОЙДЕН"
            print(f"{name}: {status}")
        
        overall = results.get('overall_result', False)
        print(f"\n{'🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ!' if overall else '⚠️ ТРЕБУЕТСЯ ДОРАБОТКА'}")
    
    def test_single_sheet(self, sheet_name: str) -> bool:
        """Тестирует обработку одного листа"""
        print(f"\n🧪 Тестирование листа: {sheet_name}")
        print("-" * 30)
        
        try:
            from crew_agents import PDFDataExtractionCrew
            from google_integration import GoogleSheetsManager, GoogleDriveManager
            
            # Инициализируем компоненты
            sheets_manager = GoogleSheetsManager(self.config)
            drive_manager = GoogleDriveManager(self.config)
            crew = PDFDataExtractionCrew(self.config, sheets_manager, drive_manager)
            
            # Тестируем извлечение данных
            result = crew.extract_data_from_sheet(sheet_name)
            
            if result:
                print(f"✅ Лист '{sheet_name}' обработан успешно")
                return True
            else:
                print(f"❌ Ошибка при обработке листа '{sheet_name}'")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка при тестировании листа: {str(e)}")
            return False

def main():
    """Основная функция для запуска тестов"""
    tester = SystemTester()
    
    # Запускаем полное тестирование
    results = tester.run_full_test()
    
    # Если все базовые тесты пройдены, можно протестировать конкретный лист
    if results.get('overall_result', False):
        print("\n" + "="*50)
        print("Для тестирования конкретного листа используйте:")
        print("tester.test_single_sheet('название_листа')")
        
        # Пример тестирования листа (раскомментируйте при необходимости)
        # tester.test_single_sheet('РП-1')

if __name__ == "__main__":
    main()
