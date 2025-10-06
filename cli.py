from database import Database
from scheduler import Scheduler
from init_db import initialize_database
import json

def display_schedule():
    try:
        db = Database()
        schedule = db.get_schedule()
        
        if not schedule:
            print("Расписание не сгенерировано!")
            return
        
        groups = db.get_all_groups()
        groups_dict = {g.id: g for g in groups}
        
        days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница"]
        time_slots = [f"{8+i}:00-{9+i}:00" for i in range(8)]
        
        schedule_matrix = {}
        
        for day in range(5):
            schedule_matrix[day] = {}
            for time_slot in range(8):
                schedule_matrix[day][time_slot] = {}
                for group in groups:
                    schedule_matrix[day][time_slot][group.id] = None
        
        for assignment in schedule:
            slot_id = assignment['slot_id']
            day = slot_id // 8
            time_slot = slot_id % 8
            group_id = assignment['group_id']
            
            schedule_matrix[day][time_slot][group_id] = {
                'room_id': assignment['room_id'],
                'teacher_name': assignment['teacher_name'],
                'subject_name': assignment['subject_name'],
                'lesson_id': assignment['lesson_id']
            }
        
        for day in range(5):
            print(f"\n{'='*80}")
            print(f"{days[day].upper():^80}")
            print(f"{'='*80}")
            
            header = f"{'Время':<12} | "
            for group in groups:
                header += f"{group.name:<20} | "
            print(header)
            print("-" * (13 + 23 * len(groups)))
            
            for time_slot in range(8):
                row = f"{time_slots[time_slot]:<12} | "
                for group in groups:
                    assignment = schedule_matrix[day][time_slot][group.id]
                    if assignment:
                        cell = f"{assignment['room_id']}-{assignment['teacher_name']}"
                        if len(assignment['subject_name']) > 0:
                            cell += f"({assignment['subject_name'][:5]})"
                        row += f"{cell:<20} | "
                    else:
                        row += f"{'':<20} | "
                print(row)
        
        print(f"\n{'='*80}")
        print("ПРИМЕЧАНИЕ: Формат ячейки - 'Аудитория-Преподаватель(Предмет)'")
        print("Подробная информация о занятиях:")
        print("-" * 80)
        
        lessons_info = {}
        for assignment in schedule:
            lesson_id = assignment['lesson_id']
            if lesson_id not in lessons_info:
                lessons_info[lesson_id] = {
                    'subject': assignment['subject_name'],
                    'teacher': assignment['teacher_name'],
                    'group': assignment['group_name']
                }
        
        for lesson_id, info in lessons_info.items():
            print(f"Занятие {lesson_id}: {info['subject']} - {info['teacher']} - группа {info['group']}")
                
    except Exception as e:
        print(f"Ошибка при отображении расписания: {e}")
        import traceback
        traceback.print_exc()

def display_simple_schedule():
    try:
        db = Database()
        schedule = db.get_schedule()
        
        if not schedule:
            print("Расписание не сгенерировано!")
            return
        
        print("\n=== СГЕНЕРИРОВАННОЕ РАСПИСАНИЕ ===")
        for assignment in schedule:
            day = assignment['slot_id'] // 8
            time_slot = assignment['slot_id'] % 8
            days = ["Пн", "Вт", "Ср", "Чт", "Пт"]
            time_str = f"{8+time_slot}:00-{9+time_slot}:00"
            
            print(f"{days[day]} {time_str}: Группа {assignment['group_name']} - "
                  f"{assignment['subject_name']} - {assignment['teacher_name']} - "
                  f"Ауд. {assignment['room_id']}")
                  
    except Exception as e:
        print(f"Ошибка при отображении расписания: {e}")

def manual_schedule_edit():
    try:
        db = Database()
        scheduler = Scheduler(db)
        
        schedule = db.get_schedule()
        if not schedule:
            print("Расписание не сгенерировано! Сначала сгенерируйте расписание.")
            return
        
        print("\n=== ТЕКУЩЕЕ РАСПИСАНИЕ ===")
        display_simple_schedule()
        
        print(f"\n{'='*80}")
        lesson_id = int(input("Введите ID занятия для редактирования: "))
        
        lesson = db.get_lesson_by_id(lesson_id)
        if not lesson:
            print(f"Занятие с ID {lesson_id} не найдено!")
            return
        
        current_entry = db.get_schedule_entry(lesson_id)
        if current_entry:
            print(f"\nТекущее размещение:")
            day = current_entry['slot_id'] // 8
            time_slot = current_entry['slot_id'] % 8
            days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница"]
            time_str = f"{8+time_slot}:00-{9+time_slot}:00"
            print(f"  {days[day]} {time_str}, Аудитория {current_entry['room_id']}")
        else:
            print("Это занятие еще не размещено в расписании")
        
        print(f"\nПоиск доступных слотов для занятия {lesson_id} ({lesson.subject_name})...")
        available_slots = scheduler.find_available_slots(lesson_id)
        
        if not available_slots:
            print("Нет доступных слотов для этого занятия!")
            return
        
        print(f"\nДОСТУПНЫЕ СЛОТЫ:")
        print("-" * 80)
        print(f"{'№':<3} {'День':<12} {'Время':<12} {'Аудитория':<10}")
        print("-" * 80)
        
        for i, slot in enumerate(available_slots, 1):
            print(f"{i:<3} {slot['day_str']:<12} {slot['time_str']:<12} {slot['room_id']:<10}")
        
        print(f"\n{'='*80}")
        choice = input("Выберите номер нового слота (или 0 для отмены): ")
        
        if choice == '0':
            print("Отмена редактирования.")
            return
        
        try:
            choice_num = int(choice) - 1
            if 0 <= choice_num < len(available_slots):
                selected_slot = available_slots[choice_num]
                
                print(f"\nВыбранный слот:")
                print(f"  День: {selected_slot['day_str']}")
                print(f"  Время: {selected_slot['time_str']}")
                print(f"  Аудитория: {selected_slot['room_id']}")
                
                confirm = input("\nПодтвердить перемещение? (y/n): ")
                if confirm.lower() == 'y':
                    result = scheduler.move_lesson(lesson_id, selected_slot['slot_id'], selected_slot['room_id'])
                    
                    if result['success']:
                        print("✓ " + result['message'])
                        
                        print(f"\nОБНОВЛЕННОЕ РАСПИСАНИЕ:")
                        display_simple_schedule()
                    else:
                        print("✗ " + result['message'])
                        if result['conflicts']:
                            print("Конфликты:")
                            for conflict in result['conflicts']:
                                print(f"  - {conflict}")
                else:
                    print("Перемещение отменено.")
            else:
                print("Неверный номер слота!")
        
        except ValueError:
            print("Неверный ввод!")
    
    except Exception as e:
        print(f"Ошибка при редактировании расписания: {e}")
        import traceback
        traceback.print_exc()

def remove_lesson_from_schedule():
    try:
        db = Database()
        
        print("\n=== УДАЛЕНИЕ ЗАНЯТИЯ ИЗ РАСПИСАНИЯ ===")
        display_simple_schedule()
        
        lesson_id = int(input("\nВведите ID занятия для удаления из расписания: "))
        
        current_entry = db.get_schedule_entry(lesson_id)
        if not current_entry:
            print(f"Занятие с ID {lesson_id} не найдено в расписании!")
            return
        
        lesson = db.get_lesson_by_id(lesson_id)
        day = current_entry['slot_id'] // 8
        time_slot = current_entry['slot_id'] % 8
        days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница"]
        time_str = f"{8+time_slot}:00-{9+time_slot}:00"
        
        print(f"\nИнформация о занятии:")
        print(f"  Предмет: {lesson.subject_name}")
        print(f"  Преподаватель: {current_entry['teacher_name']}")
        print(f"  Группа: {current_entry['group_name']}")
        print(f"  Текущее время: {days[day]} {time_str}")
        print(f"  Аудитория: {current_entry['room_id']}")
        
        confirm = input("\nВы уверены, что хотите удалить это занятие из расписания? (y/n): ")
        if confirm.lower() == 'y':
            success = db.remove_schedule_entry(lesson_id)
            if success:
                print("✓ Занятие успешно удалено из расписания!")
                
                print(f"\nОБНОВЛЕННОЕ РАСПИСАНИЕ:")
                display_simple_schedule()
            else:
                print("✗ Ошибка при удалении занятия!")
        else:
            print("Удаление отменено.")
    
    except Exception as e:
        print(f"Ошибка при удалении занятия: {e}")

def main():
    while True:
        print("\n=== Система генерации расписания ===")
        print("1. Инициализация базы данных")
        print("2. Генерация расписания")
        print("3. Просмотр расписания (табличный формат)")
        print("4. Просмотр расписания (простой список)")
        print("5. Ручное редактирование расписания")
        print("6. Удаление занятия из расписания")
        print("7. Проверка корректности расписания")
        print("8. Поиск доступных слотов для занятия")
        print("9. Выход")
        
        choice = input("\nВыберите действие: ")
        
        try:
            if choice == "1":
                initialize_database()
            
            elif choice == "2":
                db = Database()
                scheduler = Scheduler(db)
                
                print("Генерация расписания...")
                schedule = scheduler.generate_schedule()
                
                if scheduler.validate_schedule(schedule):
                    db.save_schedule(schedule)
                    print("Расписание успешно сгенерировано и сохранено!")
                    print(f"Размещено {len(schedule)} занятий из {len(db.get_all_lessons())}")
                else:
                    print("Ошибка: Сгенерированное расписание содержит конфликты!")
            
            elif choice == "3":
                display_schedule()
            
            elif choice == "4":
                display_simple_schedule()
            
            elif choice == "5":
                manual_schedule_edit()
            
            elif choice == "6":
                remove_lesson_from_schedule()
            
            elif choice == "7":
                db = Database()
                scheduler = Scheduler(db)
                schedule = db.get_schedule()
                
                if schedule:
                    if scheduler.validate_schedule(schedule):
                        print("✓ Расписание корректно!")
                    else:
                        print("✗ Расписание содержит ошибки!")
                else:
                    print("Расписание не сгенерировано!")
            
            elif choice == "8":
                try:
                    db = Database()
                    scheduler = Scheduler(db)
                    
                    lesson_id = int(input("Введите ID занятия для поиска доступных слотов: "))
                    available_slots = scheduler.find_available_slots(lesson_id)
                    
                    if available_slots:
                        print(f"\nДОСТУПНЫЕ СЛОТЫ для занятия {lesson_id}:")
                        print("-" * 80)
                        print(f"{'День':<12} {'Время':<12} {'Аудитория':<10}")
                        print("-" * 80)
                        
                        for slot in available_slots:
                            print(f"{slot['day_str']:<12} {slot['time_str']:<12} {slot['room_id']:<10}")
                        print(f"\nНайдено {len(available_slots)} доступных слотов")
                    else:
                        print("Нет доступных слотов для этого занятия!")
                
                except Exception as e:
                    print(f"Ошибка: {e}")
            
            elif choice == "9":
                print("Выход из программы.")
                break
            
            else:
                print("Неверный выбор! Попробуйте снова.")
        
        except Exception as e:
            print(f"Произошла ошибка: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()