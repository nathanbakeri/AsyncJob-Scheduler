import unittest

from chronopulse.state import SchedulerSnapshot, SnapshotStore


class SnapshotStoreTest(unittest.TestCase):
    def test_retains_recent_snapshots(self):
        store = SnapshotStore(history_size=2)
        for pending in range(3):
            snapshot = SchedulerSnapshot(
                pending=pending,
                active=0,
                last_job=None,
                concurrency=1,
            )
            store.capture(snapshot)

        self.assertEqual(len(store.all()), 2)
        latest = store.latest()
        self.assertIsNotNone(latest)
        self.assertEqual(latest.pending, 2)
        self.assertEqual(latest.concurrency, 1)


if __name__ == "__main__":
    unittest.main()
