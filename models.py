from dataclasses import dataclass
from typing import List

@dataclass
class Teacher:
    id: int
    name: str
    id_slots: List[int]

@dataclass
class Room:
    id: int
    id_slots: List[int]

@dataclass
class Group:
    id: int
    name: str

@dataclass
class Lesson:
    id: int
    subject_name: str
    id_teacher: int
    id_group: int

@dataclass
class ScheduleSlot:
    slot_id: int
    lesson_id: int
    room_id: int