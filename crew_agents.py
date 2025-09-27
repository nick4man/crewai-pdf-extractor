"""
Модуль с агентами CrewAI для извлечения данных из PDF-файлов
"""

import os
import re
from typing import List, Dict, Any, Optional
from pathlib import Path
import pandas as pd

from crewai import Agent, Task, Crew, Process
from crewai_tools import tool
from crewai_tools_pdf import PDFSearchTool
from crewai_tools_ocr import OCRTool
from crewai_tools_gsheets import GSheetsTool

from config import Config
from google_integration import GoogleSheetsManager, GoogleDriveManager

class PDFDataExtractionCrew:
    """Основной класс для управления CrewAI агентами"""
    
    def __init__(self, config: Config, sheets_manager: GoogleSheetsManager, 
                 drive_manager: GoogleDriveManager):
        self.config = config
        self.sheets_manager = sheets_manager
        self.drive_manager = drive_manager
        
        # Инициализируем инструменты
        self.pdf_tool = PDFSearchTool()
        self.ocr_tool = OCRTool()
        
        # Создаем агентов
        self.pdf_analyzer = self._create_pdf_analyzer()
        self.data_extractor = self._create_data_extractor()
        self.data_processor = self._create_data_processor()
        
    def _create_pdf_analyzer(self) -> Agent:
        """Создает агента для анализа PDF файлов"""
        return Agent(
            role='PDF Аналитик',
            goal='Анализировать PDF файлы и определять тип документа (счет-фактура, накладная и т.д.)',
            backstory="""Ты опытный аналитик документов, специализирующийся на работе с PDF файлами.
            Твоя задача - быстро и точно определить тип документа и его структуру.
            Ты умеешь распознавать счета-фактуры, товарно-транспортные накладные и другие документы.""",
            tools=[self.pdf_tool, self.ocr_tool],
            verbose=True,
            allow_delegation=False
        )
    
    def _create_data_extractor(self) -> Agent:
        """Создает агента для извлечения данных"""
        return Agent(
            role='Извлекатель данных',
            goal='Извлекать конкретные данные из счетов-фактур согласно заданным полям',
            backstory="""Ты специалист по извлечению структурированных данных из документов.
            Ты умеешь находить и извлекать номера документов, даты, наименования материалов,
            количества, единицы измерения и стоимости. Ты всегда выбираешь стоимость с НДС.""",
            tools=[self.pdf_tool, self.ocr_tool],
            verbose=True,
            allow_delegation=False
        )
    
    def _create_data_processor(self) -> Agent:
        """Создает агента для обработки данных"""
        return Agent(
            role='Обработчик данных',
            goal='Обрабатывать извлеченные данные и приводить их к нужному формату',
            backstory="""Ты эксперт по обработке и валидации данных.
            Ты умеешь рассчитывать цены за единицу, обрабатывать специальные случаи
            (например, доставка), и форматировать данные для записи в таблицу.""",
            tools=[],
            verbose=True,
            allow_delegation=False
        )
    
    def extract_data_from_sheet(self, sheet_name: str) -> bool:
        """Извлекает данные из всех PDF файлов, связанных с указанным листом"""
        try:
            print(f"🔍 Начинаем обработку листа: {sheet_name}")
            
            # Создаем папку для этого листа
            folder_path = Path(self.config.PDF_FOLDERS_BASE_PATH) / sheet_name
            folder_path.mkdir(parents=True, exist_ok=True)
            
            # Находим папку в Google Drive
            folder_id = self.drive_manager.find_folder_by_name(sheet_name)
            if not folder_id:
                print(f"❌ Папка '{sheet_name}' не найдена в Google Drive")
                return False
            
            # Получаем список PDF файлов
            pdf_files = self.drive_manager.list_files_in_folder(folder_id)
            if not pdf_files:
                print(f"❌ PDF файлы не найдены в папке '{sheet_name}'")
                return False
            
            print(f"📄 Найдено {len(pdf_files)} PDF файлов")
            
            # Обрабатываем каждый PDF файл
            all_extracted_data = []
            
            for pdf_file in pdf_files:
                print(f"  📋 Обработка файла: {pdf_file['name']}")
                
                # Скачиваем файл
                file_path = folder_path / pdf_file['name']
                if not self.drive_manager.download_file(pdf_file['id'], pdf_file['name'], str(file_path)):
                    continue
                
                # Извлекаем данные из файла
                extracted_data = self._extract_data_from_pdf(str(file_path))
                if extracted_data:
                    all_extracted_data.extend(extracted_data)
                    print(f"    ✅ Извлечено {len(extracted_data)} записей")
                else:
                    print(f"    ❌ Данные не извлечены")
            
            # Сохраняем данные в Google Sheets
            if all_extracted_data:
                return self._save_data_to_sheet(sheet_name, all_extracted_data)
            else:
                print(f"❌ Нет данных для сохранения из листа '{sheet_name}'")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка при обработке листа '{sheet_name}': {str(e)}")
            return False
    
    def _extract_data_from_pdf(self, pdf_path: str) -> List[Dict[str, Any]]:
        """Извлекает данные из одного PDF файла"""
        try:
            # Создаем задачи для CrewAI
            analysis_task = Task(
                description=f"""
                Проанализируй PDF файл по пути: {pdf_path}
                Определи:
                1. Тип документа (счет-фактура, накладная и т.д.)
                2. Структуру документа
                3. Расположение основных данных
                
                Если это счет-фактура, перейди к следующему этапу.
                """,
                agent=self.pdf_analyzer,
                expected_output="Отчет о типе документа и его структуре"
            )
            
            extraction_task = Task(
                description=f"""
                Извлеки данные из PDF файла: {pdf_path}
                
                Если это счет-фактура, извлеки следующие данные:
                - Номер документа
                - Дата документа
                - Для каждого материала:
                  - Наименование материала
                  - Количество
                  - Единица измерения
                  - Общая стоимость (выбирай ту, что с НДС - наибольшее число)
                
                Обрати внимание:
                - Если встречается "Доставка", то количество = 1, единица = "шт"
                - Всегда выбирай стоимость с НДС (наибольшее число)
                """,
                agent=self.data_extractor,
                expected_output="Список извлеченных данных в структурированном виде",
                context=[analysis_task]
            )
            
            processing_task = Task(
                description="""
                Обработай извлеченные данные:
                1. Рассчитай цену за единицу (общая стоимость / количество)
                2. Проверь корректность данных
                3. Приведи к единому формату
                4. Обработай специальные случаи (доставка)
                
                Верни данные в формате списка словарей с ключами:
                ['Номер документа', 'Дата документа', 'Материал', 'Кол-во', 'Ед-изм', 'Общая стоимость', 'Цена за ед.']
                """,
                agent=self.data_processor,
                expected_output="Обработанные данные в нужном формате",
                context=[extraction_task]
            )
            
            # Создаем команду и выполняем задачи
            crew = Crew(
                agents=[self.pdf_analyzer, self.data_extractor, self.data_processor],
                tasks=[analysis_task, extraction_task, processing_task],
                process=Process.sequential,
                verbose=True
            )
            
            result = crew.kickoff()
            
            # Парсим результат и возвращаем данные
            return self._parse_crew_result(result)
            
        except Exception as e:
            print(f"❌ Ошибка при извлечении данных из PDF: {str(e)}")
            return []
    
    def _parse_crew_result(self, result) -> List[Dict[str, Any]]:
        """Парсит результат работы CrewAI команды"""
        # Здесь нужно будет адаптировать под реальный формат ответа CrewAI
        # Пока возвращаем пустой список
        return []
    
    def _save_data_to_sheet(self, sheet_name: str, data: List[Dict[str, Any]]) -> bool:
        """Сохраняет извлеченные данные в Google Sheets"""
        try:
            # Создаем новый лист для результатов
            result_sheet_name = f"{sheet_name}_результат"
            if not self.sheets_manager.create_sheet(result_sheet_name):
                print(f"❌ Не удалось создать лист '{result_sheet_name}'")
                return False
            
            # Подготавливаем данные для записи
            headers = self.config.INVOICE_COLUMNS
            sheet_data = [headers]
            
            for row in data:
                sheet_row = [row.get(col, '') for col in headers]
                sheet_data.append(sheet_row)
            
            # Записываем данные
            return self.sheets_manager.write_sheet_data(result_sheet_name, sheet_data)
            
        except Exception as e:
            print(f"❌ Ошибка при сохранении данных: {str(e)}")
            return False
