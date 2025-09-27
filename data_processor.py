"""
Модуль для обработки и валидации извлеченных данных
"""

import re
import pandas as pd
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
from decimal import Decimal, InvalidOperation

class DataProcessor:
    """Класс для обработки извлеченных данных из PDF"""
    
    def __init__(self):
        self.date_patterns = [
            r'\d{1,2}\.\d{1,2}\.\d{4}',  # 10.09.2025
            r'\d{1,2}/\d{1,2}/\d{4}',    # 10/09/2025
            r'\d{4}-\d{2}-\d{2}',        # 2025-09-10
        ]
        
        self.number_pattern = r'[\d\s,\.]+'
        self.price_pattern = r'[\d\s,\.]+'
    
    def process_extracted_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Обрабатывает сырые извлеченные данные"""
        processed_data = []
        
        for item in raw_data:
            processed_item = self._process_single_item(item)
            if processed_item:
                processed_data.append(processed_item)
        
        return processed_data
    
    def _process_single_item(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Обрабатывает один элемент данных"""
        try:
            processed = {}
            
            # Номер документа
            processed['Номер документа'] = self._extract_document_number(item.get('document_number', ''))
            
            # Дата документа
            processed['Дата документа'] = self._extract_date(item.get('date', ''))
            
            # Материал
            processed['Материал'] = self._clean_material_name(item.get('material', ''))
            
            # Количество и единица измерения
            quantity, unit = self._extract_quantity_and_unit(item.get('quantity', ''), item.get('material', ''))
            processed['Кол-во'] = quantity
            processed['Ед-изм'] = unit
            
            # Стоимость
            processed['Общая стоимость'] = self._extract_cost(item.get('cost', ''))
            
            # Цена за единицу
            if processed['Кол-во'] and processed['Общая стоимость']:
                processed['Цена за ед.'] = self._calculate_unit_price(
                    processed['Общая стоимость'], 
                    processed['Кол-во']
                )
            else:
                processed['Цена за ед.'] = None
            
            return processed
            
        except Exception as e:
            print(f"Ошибка при обработке элемента: {e}")
            return None
    
    def _extract_document_number(self, text: str) -> str:
        """Извлекает номер документа"""
        if not text:
            return ""
        
        # Ищем паттерны номеров документов (ТД-8756, ТД-87564 и т.д.)
        patterns = [
            r'[А-Я]{2}-\d+',  # ТД-8756
            r'\b\d{4,6}\b',   # 8756, 87564
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group().strip()
        
        return text.strip()
    
    def _extract_date(self, text: str) -> str:
        """Извлекает и форматирует дату"""
        if not text:
            return ""
        
        for pattern in self.date_patterns:
            match = re.search(pattern, text)
            if match:
                date_str = match.group()
                try:
                    # Пробуем разные форматы
                    for fmt in ['%d.%m.%Y', '%d/%m/%Y', '%Y-%m-%d']:
                        try:
                            date_obj = datetime.strptime(date_str, fmt)
                            return date_obj.strftime('%d.%m.%Y')
                        except ValueError:
                            continue
                except:
                    pass
        
        return text.strip()
    
    def _clean_material_name(self, text: str) -> str:
        """Очищает название материала"""
        if not text:
            return ""
        
        # Убираем лишние пробелы и символы
        cleaned = re.sub(r'\s+', ' ', text.strip())
        
        # Убираем специальные символы в начале и конце
        cleaned = re.sub(r'^[^\w\s]*|[^\w\s]*$', '', cleaned)
        
        return cleaned
    
    def _extract_quantity_and_unit(self, quantity_text: str, material_text: str) -> tuple:
        """Извлекает количество и единицу измерения"""
        quantity = None
        unit = ""
        
        # Проверяем на доставку
        if "доставка" in material_text.lower():
            return 1, "шт"
        
        if not quantity_text:
            return quantity, unit
        
        # Извлекаем число из текста
        number_match = re.search(r'[\d,\.]+', quantity_text)
        if number_match:
            try:
                # Заменяем запятую на точку для правильного парсинга
                number_str = number_match.group().replace(',', '.')
                quantity = float(number_str)
            except ValueError:
                pass
        
        # Извлекаем единицу измерения
        unit_patterns = [
            r'\b(тн|тонн|кг|шт|м|м2|м3|л|литр|мг|г)\b',
            r'\b(ton|kg|pcs|m|m2|m3|l|liter|mg|g)\b'
        ]
        
        for pattern in unit_patterns:
            match = re.search(pattern, quantity_text.lower())
            if match:
                unit = self._normalize_unit(match.group())
                break
        
        return quantity, unit
    
    def _normalize_unit(self, unit: str) -> str:
        """Нормализует единицы измерения"""
        unit_map = {
            'тонн': 'тн', 'ton': 'тн',
            'кг': 'кг', 'kg': 'кг',
            'шт': 'шт', 'pcs': 'шт',
            'м': 'м', 'm': 'м',
            'м2': 'м2', 'm2': 'м2',
            'м3': 'м3', 'm3': 'м3',
            'литр': 'л', 'л': 'л', 'l': 'л', 'liter': 'л',
            'мг': 'мг', 'mg': 'мг',
            'г': 'г', 'g': 'г'
        }
        
        return unit_map.get(unit.lower(), unit)
    
    def _extract_cost(self, text: str) -> Optional[float]:
        """Извлекает стоимость из текста"""
        if not text:
            return None
        
        # Ищем числа в тексте
        numbers = re.findall(r'[\d\s,\.]+', text)
        
        if not numbers:
            return None
        
        # Конвертируем все числа и выбираем наибольшее (с НДС)
        costs = []
        for num_str in numbers:
            try:
                # Очищаем от пробелов и заменяем запятую на точку
                clean_str = num_str.replace(' ', '').replace(',', '.')
                cost = float(clean_str)
                costs.append(cost)
            except ValueError:
                continue
        
        if costs:
            # Возвращаем наибольшее значение (предполагаем, что это стоимость с НДС)
            return max(costs)
        
        return None
    
    def _calculate_unit_price(self, total_cost: float, quantity: float) -> Optional[float]:
        """Рассчитывает цену за единицу"""
        try:
            if quantity and quantity > 0:
                return round(total_cost / quantity, 2)
        except (TypeError, ZeroDivisionError):
            pass
        
        return None
    
    def validate_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Валидирует обработанные данные"""
        validated_data = []
        
        for item in data:
            if self._is_valid_item(item):
                validated_data.append(item)
            else:
                print(f"⚠️ Пропущен невалидный элемент: {item}")
        
        return validated_data
    
    def _is_valid_item(self, item: Dict[str, Any]) -> bool:
        """Проверяет валидность одного элемента"""
        required_fields = ['Номер документа', 'Материал']
        
        # Проверяем наличие обязательных полей
        for field in required_fields:
            if not item.get(field):
                return False
        
        # Проверяем числовые поля
        numeric_fields = ['Кол-во', 'Общая стоимость', 'Цена за ед.']
        for field in numeric_fields:
            value = item.get(field)
            if value is not None:
                try:
                    float(value)
                except (TypeError, ValueError):
                    return False
        
        return True
    
    def create_summary_report(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Создает сводный отчет по обработанным данным"""
        if not data:
            return {}
        
        df = pd.DataFrame(data)
        
        summary = {
            'total_items': len(data),
            'total_cost': df['Общая стоимость'].sum() if 'Общая стоимость' in df.columns else 0,
            'unique_materials': df['Материал'].nunique() if 'Материал' in df.columns else 0,
            'unique_documents': df['Номер документа'].nunique() if 'Номер документа' in df.columns else 0,
            'date_range': {
                'min': df['Дата документа'].min() if 'Дата документа' in df.columns else None,
                'max': df['Дата документа'].max() if 'Дата документа' in df.columns else None
            }
        }
        
        return summary
