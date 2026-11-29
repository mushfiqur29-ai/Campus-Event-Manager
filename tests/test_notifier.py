"""Tests for the notification classes (notifier.py)."""
import os
import tempfile
import unittest

from notifier import FileNotifier, Notifier


class FileNotifierTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.notifier = FileNotifier(os.path.join(self.folder.name, "messages.log"))

    def tearDown(self):
        self.folder.cleanup()

    def test_nothing_sent_gives_empty_list(self):
        self.assertEqual(self.notifier.read_all(), [])

    def test_sent_messages_can_be_read_back_in_order(self):
        self.notifier.send("a@example.com", "Hello", "First")
        self.notifier.send("b@example.com", "Hi", "Second")
        lines = self.notifier.read_all()
        self.assertEqual(len(lines), 2)
        self.assertIn("a@example.com", lines[0])
        self.assertIn("Second", lines[1])

    def test_base_class_must_be_extended(self):
        with self.assertRaises(NotImplementedError):
            Notifier().send("a@example.com", "x", "y")
        self.assertEqual(Notifier().read_all(), [])


if __name__ == "__main__":
    unittest.main()
