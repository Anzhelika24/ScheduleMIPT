from database import Database
from models import Teacher, Room, Group, Lesson
import json
import os

def initialize_database():
    db_path = "schedule.db"
    
    if os.path.exists(db_path):
        response = input("База данных уже существует. Перезаписать? (y/n): ")
        if response.lower() == 'y':
            os.remove(db_path)
        else:
            print("Инициализация отменена.")
            return
    
    db = Database()
    
    print("=== Инициализация системы расписания ===")
    
    teachers = []
    teacher_ids = set()
    print("\n--- Ввод преподавателей ---")
    n_teachers = int(input("Количество преподавателей: "))
    for i in range(n_teachers):
        print(f"\nПреподаватель {i+1}:")
        while True:
            try:
                teacher_id = int(input("ID: "))
                if teacher_id in teacher_ids:
                    print("Ошибка: ID должен быть уникальным! Попробуйте снова.")
                    continue
                break
            except ValueError:
                print("Ошибка: Введите целое число!")
        
        name = input("Имя: ")
        slots_input = input("Доступные слоты (через запятую, 0-39): ")
        id_slots = [int(slot.strip()) for slot in slots_input.split(",")]
        
        teacher = Teacher(id=teacher_id, name=name, id_slots=id_slots)
        teachers.append(teacher)
        teacher_ids.add(teacher_id)
    
    rooms = []
    room_ids = set()
    print("\n--- Ввод аудиторий ---")
    n_rooms = int(input("Количество аудиторий: "))
    for i in range(n_rooms):
        print(f"\nАудитория {i+1}:")
        while True:
            try:
                room_id = int(input("ID: "))
                if room_id in room_ids:
                    print("Ошибка: ID должен быть уникальным! Попробуйте снова.")
                    continue
                break
            except ValueError:
                print("Ошибка: Введите целое число!")
        
        slots_input = input("Доступные слоты (через запятую, 0-39): ")
        id_slots = [int(slot.strip()) for slot in slots_input.split(",")]
        
        room = Room(id=room_id, id_slots=id_slots)
        rooms.append(room)
        room_ids.add(room_id)
    
    groups = []
    group_ids = set()
    print("\n--- Ввод групп ---")
    n_groups = int(input("Количество групп: "))
    for i in range(n_groups):
        print(f"\nГруппа {i+1}:")
        while True:
            try:
                group_id = int(input("ID: "))
                if group_id in group_ids:
                    print("Ошибка: ID должен быть уникальным! Попробуйте снова.")
                    continue
                break
            except ValueError:
                print("Ошибка: Введите целое число!")
        
        name = input("Название группы: ")
        
        group = Group(id=group_id, name=name)
        groups.append(group)
        group_ids.add(group_id)
    
    lessons = []
    lesson_ids = set()
    print("\n--- Ввод занятий ---")
    n_lessons = int(input("Количество занятий: "))
    for i in range(n_lessons):
        print(f"\nЗанятие {i+1}:")
        while True:
            try:
                lesson_id = int(input("ID: "))
                if lesson_id in lesson_ids:
                    print("Ошибка: ID должен быть уникальным! Попробуйте снова.")
                    continue
                break
            except ValueError:
                print("Ошибка: Введите целое число!")
        
        subject_name = input("Название предмета: ")
        
        while True:
            try:
                teacher_id = int(input("ID преподавателя: "))
                if teacher_id not in teacher_ids:
                    print("Ошибка: Преподаватель с таким ID не существует!")
                    continue
                break
            except ValueError:
                print("Ошибка: Введите целое число!")
        
        while True:
            try:
                group_id = int(input("ID группы: "))
                if group_id not in group_ids:
                    print("Ошибка: Группа с таким ID не существует!")
                    continue
                break
            except ValueError:
                print("Ошибка: Введите целое число!")
        
        lesson = Lesson(
            id=lesson_id, 
            subject_name=subject_name, 
            id_teacher=teacher_id, 
            id_group=group_id
        )
        lessons.append(lesson)
        lesson_ids.add(lesson_id)
    
    for teacher in teachers:
        db.add_teacher(teacher)
    
    for room in rooms:
        db.add_room(room)
    
    for group in groups:
        db.add_group(group)
    
    for lesson in lessons:
        db.add_lesson(lesson)
    
    print(f"\n=== База данных инициализирована ===")
    print(f"Преподавателей: {len(teachers)}")
    print(f"Аудиторий: {len(rooms)}")
    print(f"Групп: {len(groups)}")
    print(f"Занятий: {len(lessons)}")

if __name__ == "__main__":
    initialize_database()