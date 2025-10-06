from typing import List, Dict, Any, Optional
from database import Database
from models import Teacher, Room, Group, Lesson

class Scheduler:
    def __init__(self, db: Database):
        self.db = db
        self.slots_count = 40  
    
    def generate_schedule(self) -> List[Dict[str, Any]]:
        teachers = self.db.get_all_teachers()
        rooms = self.db.get_all_rooms()
        groups = self.db.get_all_groups()
        lessons = self.db.get_all_lessons()
        
        teachers_dict = {t.id: t for t in teachers}
        rooms_dict = {r.id: r for r in rooms}
        groups_dict = {g.id: g for g in groups}
        
        schedule = []
        used_slots = {
            'teachers': {t_id: set() for t_id in teachers_dict.keys()},
            'groups': {g_id: set() for g_id in groups_dict.keys()},
            'rooms': {r_id: set() for r_id in rooms_dict.keys()}
        }
        
        def get_placement_difficulty(lesson):
            teacher_slots = set(teachers_dict[lesson.id_teacher].id_slots)
            available_rooms = [r for r in rooms if set(r.id_slots) & teacher_slots]
            return len(available_rooms)
        
        sorted_lessons = sorted(lessons, key=get_placement_difficulty)
        
        for lesson in sorted_lessons:
            placed = False
            
            for room in rooms:
                teacher_slots = set(teachers_dict[lesson.id_teacher].id_slots)
                room_slots = set(room.id_slots)
                
                available_slots = (teacher_slots & room_slots) - \
                                 used_slots['teachers'][lesson.id_teacher] - \
                                 used_slots['groups'][lesson.id_group] - \
                                 used_slots['rooms'][room.id]
                
                if available_slots:
                    slot_id = min(available_slots)
                    
                    schedule.append({
                        'slot_id': slot_id,
                        'lesson_id': lesson.id,
                        'room_id': room.id
                    })
                    
                    used_slots['teachers'][lesson.id_teacher].add(slot_id)
                    used_slots['groups'][lesson.id_group].add(slot_id)
                    used_slots['rooms'][room.id].add(slot_id)
                    
                    placed = True
                    break
            
            if not placed:
                print(f"Предупреждение: Не удалось разместить занятие {lesson.id} ({lesson.subject_name})")
        
        return schedule
    
    def validate_schedule(self, schedule: List[Dict[str, Any]]) -> bool:
        teachers = self.db.get_all_teachers()
        rooms = self.db.get_all_rooms()
        lessons = self.db.get_all_lessons()
        
        teachers_dict = {t.id: t for t in teachers}
        rooms_dict = {r.id: r for r in rooms}
        lessons_dict = {l.id: l for l in lessons}
        
        slot_assignments = {}
        
        for assignment in schedule:
            slot_id = assignment['slot_id']
            lesson_id = assignment['lesson_id']
            room_id = assignment['room_id']
            lesson = lessons_dict[lesson_id]
            
            if slot_id not in rooms_dict[room_id].id_slots:
                print(f"Ошибка: Аудитория {room_id} недоступна в слоте {slot_id}")
                return False
            
            if slot_id not in teachers_dict[lesson.id_teacher].id_slots:
                print(f"Ошибка: Преподаватель {lesson.id_teacher} недоступен в слоте {slot_id}")
                return False
            
            if slot_id in slot_assignments:
                if room_id in slot_assignments[slot_id]['rooms']:
                    print(f"Ошибка: Аудитория {room_id} занята в слоте {slot_id}")
                    return False
                if lesson.id_group in slot_assignments[slot_id]['groups']:
                    print(f"Ошибка: Группа {lesson.id_group} занята в слоте {slot_id}")
                    return False
            else:
                slot_assignments[slot_id] = {
                    'rooms': set(),
                    'teachers': set(),
                    'groups': set()
                }
            
            slot_assignments[slot_id]['rooms'].add(room_id)
            slot_assignments[slot_id]['teachers'].add(lesson.id_teacher)
            slot_assignments[slot_id]['groups'].add(lesson.id_group)
        
        return True

    def check_conflict(self, slot_id: int, lesson_id: int, room_id: int) -> Dict[str, Any]:
        teachers = self.db.get_all_teachers()
        rooms = self.db.get_all_rooms()
        lessons = self.db.get_all_lessons()
        current_schedule = self.db.get_schedule()
        
        teachers_dict = {t.id: t for t in teachers}
        rooms_dict = {r.id: r for r in rooms}
        lessons_dict = {l.id: l for l in lessons}
        
        lesson = lessons_dict[lesson_id]
        teacher = teachers_dict[lesson.id_teacher]
        room = rooms_dict[room_id]
        
        conflicts = {
            'has_conflict': False,
            'conflicts': [],
            'is_valid': True
        }
        
        if slot_id not in room.id_slots:
            conflicts['has_conflict'] = True
            conflicts['is_valid'] = False
            conflicts['conflicts'].append(f"Аудитория {room_id} недоступна в слоте {slot_id}")
        
        if slot_id not in teacher.id_slots:
            conflicts['has_conflict'] = True
            conflicts['is_valid'] = False
            conflicts['conflicts'].append(f"Преподаватель {teacher.name} недоступен в слоте {slot_id}")
        
        for assignment in current_schedule:
            if assignment['lesson_id'] == lesson_id:
                continue  
            
            if assignment['slot_id'] == slot_id:
                if assignment['room_id'] == room_id:
                    conflicts['has_conflict'] = True
                    conflicts['conflicts'].append(
                        f"Аудитория {room_id} уже занята занятием '{assignment['subject_name']}' "
                        f"(группа {assignment['group_name']})"
                    )
                
                if assignment['teacher_id'] == lesson.id_teacher:
                    conflicts['has_conflict'] = True
                    conflicts['conflicts'].append(
                        f"Преподаватель {teacher.name} уже ведет '{assignment['subject_name']}' "
                        f"в группе {assignment['group_name']}"
                    )
                
                if assignment['group_id'] == lesson.id_group:
                    conflicts['has_conflict'] = True
                    conflicts['conflicts'].append(
                        f"Группа {lesson.id_group} уже имеет занятие '{assignment['subject_name']}' "
                        f"с преподавателем {assignment['teacher_name']}"
                    )
        
        return conflicts

    def find_available_slots(self, lesson_id: int) -> List[Dict[str, Any]]:
        teachers = self.db.get_all_teachers()
        rooms = self.db.get_all_rooms()
        lessons = self.db.get_all_lessons()
        current_schedule = self.db.get_schedule()
        
        teachers_dict = {t.id: t for t in teachers}
        rooms_dict = {r.id: r for r in rooms}
        lessons_dict = {l.id: l for l in lessons}
        
        lesson = lessons_dict[lesson_id]
        teacher = teachers_dict[lesson.id_teacher]
        
        available_slots = []
        
        for room in rooms:
            for slot_id in range(self.slots_count):
                if (slot_id in teacher.id_slots and 
                    slot_id in room.id_slots):
                    
                    conflict_check = self.check_conflict(slot_id, lesson_id, room.id)
                    
                    if not conflict_check['has_conflict']:
                        available_slots.append({
                            'slot_id': slot_id,
                            'room_id': room.id,
                            'day': slot_id // 8,
                            'time_slot': slot_id % 8,
                            'time_str': f"{8 + (slot_id % 8)}:00-{9 + (slot_id % 8)}:00",
                            'day_str': ["Пн", "Вт", "Ср", "Чт", "Пт"][slot_id // 8]
                        })
        
        return available_slots

    def move_lesson(self, lesson_id: int, new_slot_id: int, new_room_id: int) -> Dict[str, Any]:
        result = {
            'success': False,
            'message': '',
            'conflicts': []
        }
        
        lesson = self.db.get_lesson_by_id(lesson_id)
        if not lesson:
            result['message'] = f"Занятие с ID {lesson_id} не найдено"
            return result
        
        conflict_check = self.check_conflict(new_slot_id, lesson_id, new_room_id)
        
        if conflict_check['is_valid'] and not conflict_check['has_conflict']:
            current_entry = self.db.get_schedule_entry(lesson_id)
            if current_entry:
                success = self.db.update_schedule_entry(lesson_id, new_slot_id, new_room_id)
            else:
                self.db.save_schedule([{'slot_id': new_slot_id, 'lesson_id': lesson_id, 'room_id': new_room_id}])
                success = True
            
            if success:
                result['success'] = True
                result['message'] = f"Занятие успешно перемещено"
            else:
                result['message'] = f"Ошибка при сохранении изменений"
        else:
            result['message'] = "Невозможно переместить занятие из-за конфликтов:"
            result['conflicts'] = conflict_check['conflicts']
        
        return result