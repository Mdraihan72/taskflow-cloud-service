import unittest

from app.models import Priority, Status, Task


class TestTask(unittest.TestCase):
    def test_create_valid_task(self):
        task = Task("Write unit tests", priority="high", description="  cover edge cases ")
        self.assertEqual(task.title, "Write unit tests")
        self.assertEqual(task.description, "cover edge cases")
        self.assertEqual(task.priority, Priority.HIGH)
        self.assertEqual(task.status, Status.TODO)
        self.assertTrue(task.id)

    def test_empty_title_rejected(self):
        with self.assertRaises(ValueError):
            Task("   ")

    def test_unknown_priority_rejected(self):
        with self.assertRaises(ValueError):
            Task("x", priority="urgent")

    def test_priority_from_enum_passthrough(self):
        task = Task("x", priority=Priority.LOW)
        self.assertEqual(task.priority, Priority.LOW)

    def test_state_transitions(self):
        task = Task("deploy")
        task.start()
        self.assertEqual(task.status, Status.IN_PROGRESS)
        task.complete()
        self.assertEqual(task.status, Status.DONE)

    def test_cannot_start_done_task(self):
        task = Task("deploy").complete()
        with self.assertRaises(ValueError):
            task.start()

    def test_to_dict_shape(self):
        d = Task("review PR", priority="medium").to_dict()
        self.assertEqual(
            set(d.keys()),
            {"id", "title", "description", "priority", "status", "created_at"},
        )
        self.assertEqual(d["priority"], "medium")
        self.assertEqual(d["status"], "todo")


if __name__ == "__main__":
    unittest.main()
