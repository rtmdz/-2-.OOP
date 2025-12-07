import csv
import xml.etree.ElementTree as ET
import os
import time
from collections import defaultdict, Counter

class Address:
    def __init__(self, city, street, house, floor):
        self.city = city
        self.street = street
        self.house = house
        self.floor = floor
    
    def __hash__(self):
        return hash((self.city, self.street, self.house, self.floor))
    
    def __eq__(self, other):
        if not isinstance(other, Address):
            return False
        return (self.city == other.city and 
                self.street == other.street and 
                self.house == other.house and 
                self.floor == other.floor)
    
    def __str__(self):
        return f"Город: {self.city}, Улица: {self.street}, Дом: {self.house}, Этажей: {self.floor}"

def detect_file_type(file_path):
    """Определяет тип файла по содержимому"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            first_line = f.readline()
            second_line = f.readline()
            
            # Проверяем на XML
            if '<?xml' in first_line or '<root>' in first_line or '<item' in first_line:
                return 'xml'
            
            # Проверяем на CSV (содержит разделители и данные)
            if ';' in first_line or ';' in second_line:
                return 'csv'
            if 'city' in first_line.lower() and 'street' in first_line.lower():
                return 'csv'
            if any(word in first_line.lower() for word in ['город', 'улица', 'дом', 'этаж']):
                return 'csv'
                
    except:
        pass
    
    return 'unknown'

def read_csv_file(file_path):
    """Читает CSV файл"""
    addresses = []
    print(f"📖 Читаю CSV файл: {os.path.basename(file_path)}")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
            
            # Пробуем разные разделители
            for delimiter in [';', ',', '\t']:
                try:
                    reader = csv.reader(content.splitlines(), delimiter=delimiter, quotechar='"')
                    temp_addresses = []
                    
                    for i, row in enumerate(reader):
                        # Пропускаем пустые строки
                        if not any(row):
                            continue
                            
                        # Пропускаем заголовок
                        if i == 0 and any('city' in cell.lower() for cell in row if cell):
                            print(f"   📋 Заголовок найден")
                            continue
                        
                        if len(row) >= 4:
                            try:
                                city = str(row[0]).strip().replace('"', '').replace("'", "")
                                street = str(row[1]).strip().replace('"', '').replace("'", "")
                                house = str(row[2]).strip().replace('"', '').replace("'", "")
                                floor_str = str(row[3]).strip().replace('"', '').replace("'", "")
                                floor = int(float(floor_str)) if floor_str else 1
                                
                                if city and street and house:
                                    temp_addresses.append(Address(city, street, house, floor))
                                    if len(temp_addresses) <= 5:  # Показываем первые 5 записей
                                        print(f"   ✅ {city}, {street}, {house}, {floor}")
                                    
                            except (ValueError, IndexError) as e:
                                if i > 0:
                                    print(f"   ❌ Ошибка в строке {i}: {e}")
                    
                    if temp_addresses:
                        print(f"   ✅ Найдено {len(temp_addresses)} записей с разделителем '{delimiter}'")
                        addresses = temp_addresses
                        break
                        
                except Exception as e:
                    continue
                        
    except Exception as e:
        print(f"❌ Ошибка при чтении CSV: {e}")
    
    print(f"📊 Из CSV прочитано: {len(addresses)} записей")
    return addresses

def read_xml_file(file_path):
    """Читает XML файл"""
    addresses = []
    print(f"📖 Читаю XML файл: {os.path.basename(file_path)}")
    
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        for item in root.findall('item'):
            try:
                city = item.get('city', '').strip()
                street = item.get('street', '').strip()
                house = item.get('house', '').strip()
                floor = int(item.get('floor', 1))
                
                if city and street and house:
                    addresses.append(Address(city, street, house, floor))
                    if len(addresses) <= 5:  # Показываем первые 5 записей
                        print(f"   ✅ {city}, {street}, {house}, {floor}")
                        
            except (ValueError, TypeError) as e:
                print(f"   ❌ Ошибка в XML элементе: {e}")
                
    except Exception as e:
        print(f"❌ Ошибка при чтении XML: {e}")
    
    print(f"📊 Из XML прочитано: {len(addresses)} записей")
    return addresses

def analyze_data(addresses):
    """Анализирует данные и показывает статистику"""
    if not addresses:
        print("❌ Нет данных для анализа!")
        return
    
    print("\n" + "="*60)
    print("📊 АНАЛИЗ ДАННЫХ ИЗ ОБОИХ ФАЙЛОВ")
    print("="*60)
    
    # Общая статистика
    total_records = len(addresses)
    unique_cities = len(set(addr.city for addr in addresses))
    
    print(f"Всего записей: {total_records}")
    print(f"Уникальных городов: {unique_cities}")
    
    # Находим дубликаты
    from collections import Counter
    counter = Counter(addresses)
    duplicates = [(addr, count) for addr, count in counter.items() if count > 1]
    
    if duplicates:
        print(f"\n🔍 Дублирующиеся записи ({len(duplicates)}):")
        for addr, count in duplicates:
            print(f"   {addr} (повторений: {count})")
    else:
        print("\n✅ Дублирующиеся записи: не найдено")
    
    # Статистика по этажам
    city_stats = defaultdict(lambda: {1: 0, 2: 0, 3: 0, 4: 0, 5: 0})
    for address in addresses:
        if 1 <= address.floor <= 5:
            city_stats[address.city][address.floor] += 1
    
    print("\n🏢 Статистика по этажам в городах:")
    for city, floors in sorted(city_stats.items()):
        print(f"\n   {city}:")
        for floor_num in range(1, 6):
            count = floors[floor_num]
            if count > 0:
                print(f"     {floor_num} этажных: {count}")
    
    print("="*60)

def main():
    print("="*70)
    print("🚀 ПРОГРАММА ДЛЯ АНАЛИЗА CSV И XML ФАЙЛОВ")
    print("="*70)
    
    # Путь к вашей папке
    folder_path = r"C:\Users\Azur\OneDrive\Desktop\oop"
    
    if not os.path.exists(folder_path):
        print(f"❌ Папка не найдена: {folder_path}")
        return
    
    # Получаем все файлы в папке
    all_files = []
    for file in os.listdir(folder_path):
        full_path = os.path.join(folder_path, file)
        if os.path.isfile(full_path):
            all_files.append(full_path)
    
    print("🔍 Найденные файлы:")
    for file_path in all_files:
        file_size = os.path.getsize(file_path)
        print(f"   📄 {os.path.basename(file_path)} ({file_size} bytes)")
    
    if len(all_files) < 2:
        print("❌ Нужно как минимум 2 файла (CSV и XML)")
        return
    
    # Автоматически определяем типы файлов
    csv_file = None
    xml_file = None
    
    for file_path in all_files:
        file_type = detect_file_type(file_path)
        print(f"   🔍 {os.path.basename(file_path)} -> {file_type.upper()}")
        
        if file_type == 'csv' and not csv_file:
            csv_file = file_path
        elif file_type == 'xml' and not xml_file:
            xml_file = file_path
    
    # Если не определили автоматически, используем первые 2 файла
    if not csv_file or not xml_file:
        print("   ⚠️ Автоматическое определение не сработало, использую первые 2 файла")
        csv_file = all_files[0]
        xml_file = all_files[1] if len(all_files) > 1 else all_files[0]
    
    print(f"\n✅ Буду использовать:")
    print(f"   CSV: {os.path.basename(csv_file)}")
    print(f"   XML: {os.path.basename(xml_file)}")
    
    # Читаем оба файла
    all_addresses = []
    start_time = time.time()
    
    # Читаем CSV файл
    csv_addresses = read_csv_file(csv_file)
    all_addresses.extend(csv_addresses)
    
    # Читаем XML файл  
    xml_addresses = read_xml_file(xml_file)
    all_addresses.extend(xml_addresses)
    
    processing_time = time.time() - start_time
    
    # Анализируем данные
    analyze_data(all_addresses)
    print(f"\n⏱️ Общее время обработки: {processing_time:.2f} секунд")
    
    # Ждем перед выходом
    input("\nНажмите Enter для выхода...")

if __name__ == "__main__":
    main()