import sqlite3
import json
from typing import List, Dict, Any, Optional
from models import Teacher, Room, Group, Lesson

class Database:
    def __init__(self, db_path="schedule.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS teachers (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                id_slots TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY,
                id_slots TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY,
                subject_name TEXT NOT NULL,
                id_teacher INTEGER NOT NULL,
                id_group INTEGER NOT NULL,
                FOREIGN KEY (id_teacher) REFERENCES teachers (id),
                FOREIGN KEY (id_group) REFERENCES groups (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS schedule (
                slot_id INTEGER NOT NULL,
                lesson_id INTEGER NOT NULL,
                room_id INTEGER NOT NULL,
                PRIMARY KEY (slot_id, lesson_id),
                FOREIGN KEY (lesson_id) REFERENCES lessons (id),
                FOREIGN KEY (room_id) REFERENCES rooms (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_teacher(self, teacher: Teacher):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO teachers (id, name, id_slots) VALUES (?, ?, ?)',
            (teacher.id, teacher.name, json.dumps(teacher.id_slots))
        )
        conn.commit()
        conn.close()
    
    def add_room(self, room: Room):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO rooms (id, id_slots) VALUES (?, ?)',
            (room.id, json.dumps(room.id_slots))
        )
        conn.commit()
        conn.close()
    
    def add_group(self, group: Group):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO groups (id, name) VALUES (?, ?)',
            (group.id, group.name)
        )
        conn.commit()
        conn.close()
    
    def add_lesson(self, lesson: Lesson):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO lessons (id, subject_name, id_teacher, id_group) VALUES (?, ?, ?, ?)',
            (lesson.id, lesson.subject_name, lesson.id_teacher, lesson.id_group)
        )
        conn.commit()
        conn.close()
    
    def get_all_teachers(self) -> List[Teacher]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, id_slots FROM teachers')
        teachers = []
        for row in cursor.fetchall():
            teachers.append(Teacher(
                id=row[0],
                name=row[1],
                id_slots=json.loads(row[2])
            ))
        conn.close()
        return teachers
    
    def get_all_rooms(self) -> List[Room]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT id, id_slots FROM rooms')
        rooms = []
        for row in cursor.fetchall():
            rooms.append(Room(
                id=row[0],
                id_slots=json.loads(row[1])
            ))
        conn.close()
        return rooms
    
    def get_all_groups(self) -> List[Group]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT id, name FROM groups')
        groups = []
        for row in cursor.fetchall():
            groups.append(Group(
                id=row[0],
                name=row[1]
            ))
        conn.close()
        return groups
    
    def get_all_lessons(self) -> List[Lesson]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT id, subject_name, id_teacher, id_group FROM lessons')
        lessons = []
        for row in cursor.fetchall():
            lessons.append(Lesson(
                id=row[0],
                subject_name=row[1],
                id_teacher=row[2],
                id_group=row[3]
            ))
        conn.close()
        return lessons
    
    def save_schedule(self, schedule: List[Dict[str, Any]]):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM schedule')
        
        for slot in schedule:
            cursor.execute(
                'INSERT INTO schedule (slot_id, lesson_id, room_id) VALUES (?, ?, ?)',
                (slot['slot_id'], slot['lesson_id'], slot['room_id'])
            )
        
        conn.commit()
        conn.close()
    
    def get_schedule(self) -> List[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.slot_id, s.lesson_id, s.room_id, l.subject_name, l.id_teacher, l.id_group, 
                   t.name as teacher_name, g.name as group_name, r.id_slots as room_slots
            FROM schedule s
            JOIN lessons l ON s.lesson_id = l.id
            JOIN teachers t ON l.id_teacher = t.id
            JOIN groups g ON l.id_group = g.id
            JOIN rooms r ON s.room_id = r.id
        ''')
        
        schedule = []
        for row in cursor.fetchall():
            schedule.append({
                'slot_id': row[0],
                'lesson_id': row[1],
                'room_id': row[2],
                'subject_name': row[3],
                'teacher_id': row[4],
                'group_id': row[5],
                'teacher_name': row[6],
                'group_name': row[7],
                'room_slots': json.loads(row[8])
            })
        
        conn.close()
        return schedule

    def get_lesson_by_id(self, lesson_id: int) -> Optional[Lesson]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT id, subject_name, id_teacher, id_group FROM lessons WHERE id = ?', (lesson_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return Lesson(id=row[0], subject_name=row[1], id_teacher=row[2], id_group=row[3])
        return None

    def get_schedule_entry(self, lesson_id: int) -> Optional[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.slot_id, s.lesson_id, s.room_id, l.subject_name, l.id_teacher, l.id_group, 
                t.name as teacher_name, g.name as group_name, r.id_slots as room_slots
            FROM schedule s
            JOIN lessons l ON s.lesson_id = l.id
            JOIN teachers t ON l.id_teacher = t.id
            JOIN groups g ON l.id_group = g.id
            JOIN rooms r ON s.room_id = r.id
            WHERE s.lesson_id = ?
        ''', (lesson_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'slot_id': row[0],
                'lesson_id': row[1],
                'room_id': row[2],
                'subject_name': row[3],
                'teacher_id': row[4],
                'group_id': row[5],
                'teacher_name': row[6],
                'group_name': row[7],
                'room_slots': json.loads(row[8])
            }
        return None

    def update_schedule_entry(self, lesson_id: int, new_slot_id: int, new_room_id: int) -> bool:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                'UPDATE schedule SET slot_id = ?, room_id = ? WHERE lesson_id = ?',
                (new_slot_id, new_room_id, lesson_id)
            )
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка при обновлении расписания: {e}")
            return False

    def remove_schedule_entry(self, lesson_id: int) -> bool:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM schedule WHERE lesson_id = ?', (lesson_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка при удалении из расписания: {e}")
            return False