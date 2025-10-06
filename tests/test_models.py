import unittest
from models import Teacher, Room, Group, Lesson, ScheduleSlot

class TestModels(unittest.TestCase):
    
    def test_teacher_creation(self):
        teacher = Teacher(id=1, name="Иванов", id_slots=[0, 1, 2])
        self.assertEqual(teacher.id, 1)
        self.assertEqual(teacher.name, "Иванов")
        self.assertEqual(teacher.id_slots, [0, 1, 2])
    
    def test_room_creation(self):
        room = Room(id=1, id_slots=[0, 1, 2, 3])
        self.assertEqual(room.id, 1)
        self.assertEqual(room.id_slots, [0, 1, 2, 3])
    
    def test_group_creation(self):
        group = Group(id=1, name="Группа 1")
        self.assertEqual(group.id, 1)
        self.assertEqual(group.name, "Группа 1")
    
    def test_lesson_creation(self):
        lesson = Lesson(id=1, subject_name="Математика", id_teacher=1, id_group=1)
        self.assertEqual(lesson.id, 1)
        self.assertEqual(lesson.subject_name, "Математика")
        self.assertEqual(lesson.id_teacher, 1)
        self.assertEqual(lesson.id_group, 1)
    
    def test_schedule_slot_creation(self):
        slot = ScheduleSlot(slot_id=0, lesson_id=1, room_id=1)
        self.assertEqual(slot.slot_id, 0)
        self.assertEqual(slot.lesson_id, 1)
        self.assertEqual(slot.room_id, 1)

if __name__ == '__main__':
    unittest.main()