from typing import Dict, List
from .schemas import Task

class Storage:
    def __init__(self):
        self.tasks: Dict[int, Task] = {}
        self.task_id_counter = 1

    def clear(self):
        self.tasks = {}
        self.task_id_counter = 1

storage = Storage()

def get_storage():
    return storage
