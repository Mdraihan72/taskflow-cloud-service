import unittest

from app.service import TaskService


class TestTaskService(unittest.TestCase):
    def setUp(self):
        self.svc = TaskService()

    def test_create_and_list(self):
        self.svc.create_task("ship feature", priority="high")
        self.svc.create_task("write docs", priority="low")
        tasks = self.svc.list_tasks()
        self.assertEqual(len(tasks), 2)
        # list is ordered by priority: high before low
        self.assertEqual(tasks[0]["title"], "ship feature")

    def test_next_task_is_most_urgent(self):
        self.svc.create_task("later", priority="low")
        self.svc.create_task("now", priority="high")
        self.assertEqual(self.svc.next_task()["title"], "now")

    def test_complete_unknown_task_returns_none(self):
        self.assertIsNone(self.svc.complete_task("does-not-exist"))

    def test_complete_task(self):
        created = self.svc.create_task("deploy", priority="high")
        done = self.svc.complete_task(created["id"])
        self.assertEqual(done["status"], "done")
        self.assertIsNone(self.svc.next_task())

    def test_invalid_title_raises(self):
        with self.assertRaises(ValueError):
            self.svc.create_task("")

    def test_health_and_stats(self):
        self.svc.create_task("task", priority="medium")
        self.assertEqual(self.svc.health()["status"], "ok")
        self.assertEqual(self.svc.stats()["active_tasks"], 1)
        self.assertIn("cache", self.svc.stats())


if __name__ == "__main__":
    unittest.main()
