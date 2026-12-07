import unittest

from app.models import Task
from app.scheduler import PriorityScheduler


class TestPriorityScheduler(unittest.TestCase):
    def test_peek_returns_highest_priority(self):
        sched = PriorityScheduler()
        low = sched.add(Task("low", priority="low"))
        high = sched.add(Task("high", priority="high"))
        sched.add(Task("medium", priority="medium"))
        self.assertEqual(sched.peek().id, high.id)
        self.assertNotEqual(sched.peek().id, low.id)

    def test_fifo_within_same_priority(self):
        sched = PriorityScheduler()
        first = sched.add(Task("first", priority="medium"))
        sched.add(Task("second", priority="medium"))
        self.assertEqual(sched.pop().id, first.id)

    def test_pop_removes_task(self):
        sched = PriorityScheduler()
        sched.add(Task("only", priority="high"))
        self.assertIsNotNone(sched.pop())
        self.assertIsNone(sched.pop())

    def test_completed_tasks_are_skipped(self):
        sched = PriorityScheduler()
        urgent = sched.add(Task("urgent", priority="high"))
        normal = sched.add(Task("normal", priority="medium"))
        urgent.complete()
        self.assertEqual(sched.peek().id, normal.id)

    def test_len_counts_only_active(self):
        sched = PriorityScheduler()
        t = sched.add(Task("a", priority="high"))
        sched.add(Task("b", priority="low"))
        self.assertEqual(len(sched), 2)
        t.complete()
        self.assertEqual(len(sched), 1)


if __name__ == "__main__":
    unittest.main()
