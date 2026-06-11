import csv
import re

# Читаем файл
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

header = contacts_list[0]
contacts = contacts_list[1:]

# 1. Нормализуем ФИО
def split_name(lastname, firstname, surname):
    # Если surname пустой, а в lastname есть пробелы — разбиваем ФИО
    if not surname and ' ' in lastname:
        parts = lastname.split(' ')
        if len(parts) >= 2:
            return parts[0], parts[1], ' '.join(parts[2:]) if len(parts) > 2 else ''
    return lastname, firstname, surname

# 2. Нормализуем телефон
def format_phone(phone):
    if not phone:
        return phone
    
    # Извлекаем добавочный номер
    addon = ''
    addon_match = re.search(r'[Д][О][Б][\.\s]*(\d+)', phone, re.IGNORECASE)
    if addon_match:
        addon = ' доб.' + addon_match.group(1)
        phone = re.sub(r'[Д][О][Б][\.\s]*\d+', '', phone, flags=re.IGNORECASE)
    
    # Убираем лишние символы
    phone = phone.replace(' ', '').replace('(', '').replace(')', '').replace('-', '')
    
    # Заменяем 8 на +7
    if phone.startswith('8'):
        phone = '+7' + phone[1:]
    elif not phone.startswith('+7'):
        phone = '+7' + phone
    
    # Форматируем
    if len(phone) == 11:
        phone = '+7(' + phone[1:4] + ')' + phone[4:7] + '-' + phone[7:9] + '-' + phone[9:11]
    
    return phone + addon

# 3. Объединяем дубликаты
contacts_dict = {}

for row in contacts:
    lastname, firstname, surname, org, position, phone, email = row
    
    # Нормализуем ФИО
    lastname, firstname, surname = split_name(lastname, firstname, surname)
    
    # Ключ для группировки по Фамилии + Имени
    key = (lastname.lower().strip(), firstname.lower().strip())
    
    # Нормализуем телефон
    if phone:
        phone = format_phone(phone)
    
    # Объединяем: если поле пустое — берём из новой записи
    if key in contacts_dict:
        existing = contacts_dict[key]
        for i in range(7):
            if not existing[i] and row[i]:
                existing[i] = row[i]
    else:
        contacts_dict[key] = [lastname.strip(), firstname.strip(), surname.strip(), org, position, phone, email]

contacts_list = [header] + list(contacts_dict.values())

# Вывод результата
print("Результат:")
for contact in contacts_list:
    print(contact)

# Сохраняем
with open("phonebook.csv", "w", encoding="utf-8") as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(contacts_list)

print("\nФайл phonebook.csv сохранен!")
