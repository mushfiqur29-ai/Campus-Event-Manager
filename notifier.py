"""Notifications module.

A real project would send emails here. We keep it simple: FileNotifier writes each
message to a text file, like a pretend email server. Because every notifier has the
same send() method, we could later add EmailNotifier or SmsNotifier without changing
the rest of the code. In the tests we replace the notifier with a mock.
"""
import os
from datetime import datetime


class Notifier:
    def send(self, to_email, subject, message):
        raise NotImplementedError("Child classes must write this method")

    def read_all(self):
        return []


class FileNotifier(Notifier):
    def __init__(self, file_path="notifications.log"):
        self.file_path = file_path

    def send(self, to_email, subject, message):
        time_text = datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(self.file_path, "a", encoding="utf-8") as log_file:
            log_file.write(f"[{time_text}] To: {to_email} | {subject} | {message}\n")

    def read_all(self):
        """Return all sent messages, newest last. Empty list if nothing was sent yet."""
        if not os.path.exists(self.file_path):
            return []
        with open(self.file_path, encoding="utf-8") as log_file:
            return [line.strip() for line in log_file if line.strip()]
