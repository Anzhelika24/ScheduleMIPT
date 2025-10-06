import unittest
import tempfile
import os
import sys
from io import StringIO

sys.stderr = StringIO()
sys.stdout = StringIO()

from database import Database
from scheduler import Scheduler
from models import Teacher, Room, Group, Lesson

sys.stderr = sys.__stderr__
sys.stdout = sys.__stdout__

class TestScheduler(unittest.TestCase):
    
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.db_path = self.temp_db.name
        self.db = Database(self.db_path)
        
        self.setup_test_data()
    
    def tearDown(self):
        self.temp_db.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)
    
    def setup_test_data(self):
        teacher1 = Teacher(id=1, name="Иванов", id_slots=[0, 1, 2, 3, 4, 5])
        teacher2 = Teacher(id=2, name="Петров", id_slots=[0, 1, 2, 3, 4, 5])
        self.db.add_teacher(teacher1)
        self.db.add_teacher(teacher2)
        
        room1 = Room(id=1, id_slots=[0, 1, 2, 3, 4, 5])
        room2 = Room(id=2, id_slots=[0, 1, 2, 3, 4, 5])
        self.db.add_room(room1)
        self.db.add_room(room2)
        
        group1 = Group(id=1, name="Группа 1")
        group2 = Group(id=2, name="Группа 2")
        self.db.add_group(group1)
        self.db.add_group(group2)
        
        lessons = [
            Lesson(id=1, subject_name="Математика", id_teacher=1, id_group=1),
            Lesson(id=2, subject_name="Физика", id_teacher=2, id_group=1),
            Lesson(id=3, subject_name="Информатика", id_teacher=1, id_group=2),
            Lesson(id=4, subject_name="Химия", id_teacher=2, id_group=2)
        ]
        
        for lesson in lessons:
            self.db.add_lesson(lesson)
    
    def test_scheduler_initialization(self):
        scheduler = Scheduler(self.db)
        self.assertEqual(scheduler.slots_count, 40)
        self.assertEqual(scheduler.db, self.db)
    
    def test_generate_schedule(self):
        scheduler = Scheduler(self.db)
        schedule = scheduler.generate_schedule()
        
        self.assertIsInstance(schedule, list)
        
        lessons = self.db.get_all_lessons()
        self.assertTrue(len(schedule) <= len(lessons))
    
    def test_validate_schedule(self):
        scheduler = Scheduler(self.db)
        
        correct_schedule = [
            {'slot_id': 0, 'lesson_id': 1, 'room_id': 1},
            {'slot_id': 1, 'lesson_id': 2, 'room_id': 2},
            {'slot_id': 2, 'lesson_id': 3, 'room_id': 1},
            {'slot_id': 3, 'lesson_id': 4, 'room_id': 2}
        ]
        
        is_valid = scheduler.validate_schedule(correct_schedule)
        self.assertTrue(is_valid)
        
        invalid_schedule = [
            {'slot_id': 0, 'lesson_id': 1, 'room_id': 1},
            {'slot_id': 0, 'lesson_id': 2, 'room_id': 1}  
        ]
        
        is_valid = scheduler.validate_schedule(invalid_schedule)
        self.assertFalse(is_valid)
    
    def test_check_conflict(self):
        scheduler = Scheduler(self.db)
        
        test_schedule = [
            {'slot_id': 0, 'lesson_id': 1, 'room_id': 1}
        ]
        self.db.save_schedule(test_schedule)
        
        conflict_check = scheduler.check_conflict(0, 2, 1)  
        self.assertTrue(conflict_check['has_conflict'])
        
        conflict_check = scheduler.check_conflict(1, 2, 1) 
        self.assertFalse(conflict_check['has_conflict'])
    
    def test_find_available_slots(self):
        scheduler = Scheduler(self.db)
        
        available_slots = scheduler.find_available_slots(1)
        self.assertIsInstance(available_slots, list)
        
        if available_slots:
            slot = available_slots[0]
            self.assertIn('slot_id', slot)
            self.assertIn('room_id', slot)
            self.assertIn('day', slot)
            self.assertIn('time_slot', slot)
    
    def test_move_lesson(self):
        scheduler = Scheduler(self.db)
        
        initial_schedule = [
            {'slot_id': 0, 'lesson_id': 1, 'room_id': 1}
        ]
        self.db.save_schedule(initial_schedule)
        
        result = scheduler.move_lesson(1, 1, 2)  
        
        self.assertTrue(result['success'])
        self.assertEqual(result['message'], "Занятие успешно перемещено")
        
        updated_schedule = self.db.get_schedule()
        self.assertEqual(len(updated_schedule), 1)
        self.assertEqual(updated_schedule[0]['slot_id'], 1)
        self.assertEqual(updated_schedule[0]['room_id'], 2)

if __name__ == '__main__':
    unittest.main()