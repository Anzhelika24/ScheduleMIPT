import unittest
import os
import tempfile
from database import Database
from models import Teacher, Room, Group, Lesson

class TestDatabase(unittest.TestCase):
    
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.db_path = self.temp_db.name
        self.db = Database(self.db_path)
    
    def tearDown(self):
        self.temp_db.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)
    
    def test_database_initialization(self):
        teachers = self.db.get_all_teachers()
        rooms = self.db.get_all_rooms()
        groups = self.db.get_all_groups()
        lessons = self.db.get_all_lessons()
        
        self.assertIsInstance(teachers, list)
        self.assertIsInstance(rooms, list)
        self.assertIsInstance(groups, list)
        self.assertIsInstance(lessons, list)
    
    def test_add_teacher(self):
        teacher = Teacher(id=1, name="Иванов", id_slots=[0, 1, 2])
        self.db.add_teacher(teacher)
        
        teachers = self.db.get_all_teachers()
        self.assertEqual(len(teachers), 1)
        self.assertEqual(teachers[0].name, "Иванов")
        self.assertEqual(teachers[0].id_slots, [0, 1, 2])
    
    def test_add_room(self):
        room = Room(id=1, id_slots=[0, 1, 2, 3])
        self.db.add_room(room)
        
        rooms = self.db.get_all_rooms()
        self.assertEqual(len(rooms), 1)
        self.assertEqual(rooms[0].id, 1)
        self.assertEqual(rooms[0].id_slots, [0, 1, 2, 3])
    
    def test_add_group(self):
        group = Group(id=1, name="Группа 1")
        self.db.add_group(group)
        
        groups = self.db.get_all_groups()
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0].name, "Группа 1")
    
    def test_add_lesson(self):
        teacher = Teacher(id=1, name="Иванов", id_slots=[0, 1, 2])
        group = Group(id=1, name="Группа 1")
        self.db.add_teacher(teacher)
        self.db.add_group(group)
        
        lesson = Lesson(id=1, subject_name="Математика", id_teacher=1, id_group=1)
        self.db.add_lesson(lesson)
        
        lessons = self.db.get_all_lessons()
        self.assertEqual(len(lessons), 1)
        self.assertEqual(lessons[0].subject_name, "Математика")
    
    def test_save_and_get_schedule(self):
        teacher = Teacher(id=1, name="Иванов", id_slots=[0, 1, 2])
        group = Group(id=1, name="Группа 1")
        room1 = Room(id=1, id_slots=[0, 1, 2])
        room2 = Room(id=2, id_slots=[0, 1, 2])
        
        self.db.add_teacher(teacher)
        self.db.add_group(group)
        self.db.add_room(room1)
        self.db.add_room(room2)
        
        lesson1 = Lesson(id=1, subject_name="Математика", id_teacher=1, id_group=1)
        lesson2 = Lesson(id=2, subject_name="Физика", id_teacher=1, id_group=1)
        self.db.add_lesson(lesson1)
        self.db.add_lesson(lesson2)
        
        schedule_data = [
            {'slot_id': 0, 'lesson_id': 1, 'room_id': 1},
            {'slot_id': 1, 'lesson_id': 2, 'room_id': 2}
        ]
        
        self.db.save_schedule(schedule_data)
        schedule = self.db.get_schedule()
        
        self.assertEqual(len(schedule), 2)
        self.assertEqual(schedule[0]['slot_id'], 0)
        self.assertEqual(schedule[1]['slot_id'], 1)
    
    def test_get_lesson_by_id(self):
        teacher = Teacher(id=1, name="Иванов", id_slots=[0, 1, 2])
        group = Group(id=1, name="Группа 1")
        self.db.add_teacher(teacher)
        self.db.add_group(group)
        
        lesson = Lesson(id=1, subject_name="Математика", id_teacher=1, id_group=1)
        self.db.add_lesson(lesson)
        
        retrieved_lesson = self.db.get_lesson_by_id(1)
        self.assertIsNotNone(retrieved_lesson)
        self.assertEqual(retrieved_lesson.subject_name, "Математика")
        
        non_existent_lesson = self.db.get_lesson_by_id(999)
        self.assertIsNone(non_existent_lesson)

if __name__ == '__main__':
    unittest.main()