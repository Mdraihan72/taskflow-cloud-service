import unittest

from app.cache import LRUCache


class TestLRUCache(unittest.TestCase):
    def test_put_and_get(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        self.assertEqual(cache.get("a"), 1)

    def test_miss_returns_default(self):
        cache = LRUCache(capacity=2)
        self.assertIsNone(cache.get("missing"))
        self.assertEqual(cache.get("missing", 0), 0)

    def test_eviction_is_least_recently_used(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.get("a")          # 'a' becomes most-recent; 'b' is now LRU
        cache.put("c", 3)       # evicts 'b'
        self.assertEqual(cache.get("a"), 1)
        self.assertEqual(cache.get("c"), 3)
        self.assertIsNone(cache.get("b"))

    def test_put_updates_existing_value(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        cache.put("a", 99)
        self.assertEqual(cache.get("a"), 99)
        self.assertEqual(len(cache), 1)

    def test_invalid_capacity_rejected(self):
        with self.assertRaises(ValueError):
            LRUCache(capacity=0)

    def test_stats_track_hits_and_misses(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        cache.get("a")          # hit
        cache.get("z")          # miss
        stats = cache.stats()
        self.assertEqual(stats["hits"], 1)
        self.assertEqual(stats["misses"], 1)
        self.assertEqual(stats["hit_ratio"], 0.5)


if __name__ == "__main__":
    unittest.main()
