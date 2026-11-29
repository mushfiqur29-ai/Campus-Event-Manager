"""Browser test with Selenium: a real Chrome clicks through the real website.

If Selenium or Chrome is not available, these tests are SKIPPED instead of failing.
(GitHub Actions has Chrome installed, so they run there.)
"""
import os
import tempfile
import threading
import unittest
from datetime import date, timedelta

from werkzeug.serving import make_server

from app import create_app
from notifier import FileNotifier

try:
    from selenium import webdriver
    from selenium.common.exceptions import WebDriverException
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import Select
except ImportError:  # selenium is not installed
    webdriver = None


class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if webdriver is None:
            raise unittest.SkipTest("selenium is not installed")

        # Start the real website in a background thread on any free port
        cls.folder = tempfile.TemporaryDirectory()
        notifier = FileNotifier(os.path.join(cls.folder.name, "notifications.log"))
        app = create_app(db_path=":memory:", notifier=notifier)
        cls.server = make_server("127.0.0.1", 0, app, threaded=True)
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

        # Start Chrome without a visible window ("headless")
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        try:
            cls.browser = webdriver.Chrome(options=options)
        except WebDriverException as error:
            cls.server.shutdown()
            cls.folder.cleanup()
            raise unittest.SkipTest(f"Chrome could not be started: {error}")

    @classmethod
    def tearDownClass(cls):
        cls.browser.quit()
        cls.server.shutdown()
        cls.folder.cleanup()

    def message_text(self):
        return self.browser.find_element(By.CLASS_NAME, "message").text

    def test_invalid_email_shows_error_message(self):
        self.browser.get(self.base_url + "/students")
        self.browser.find_element(By.ID, "name").send_keys("Bad Email Student")
        self.browser.find_element(By.ID, "email").send_keys("not-an-email")
        self.browser.find_element(By.ID, "add-student").click()
        self.assertIn("valid email", self.message_text())

    def test_register_a_member_for_a_workshop(self):
        browser = self.browser
        event_date = (date.today() + timedelta(days=10)).isoformat()

        # 1. Add a club member
        browser.get(self.base_url + "/students")
        browser.find_element(By.ID, "name").send_keys("Asha Rahman")
        browser.find_element(By.ID, "email").send_keys("asha@example.com")
        browser.find_element(By.ID, "is_member").click()
        browser.find_element(By.ID, "add-student").click()
        self.assertIn("Student added", self.message_text())

        # 2. Create a workshop
        browser.get(self.base_url + "/events")
        Select(browser.find_element(By.ID, "kind")).select_by_value("workshop")
        browser.find_element(By.ID, "title").send_keys("Selenium Workshop")
        browser.find_element(By.ID, "event_date").send_keys(event_date)
        browser.find_element(By.ID, "add-event").click()
        self.assertIn("Event created", self.message_text())

        # 3. Register the member for it (workshop 200 Tk, member discount 20% -> 160 Tk)
        browser.get(self.base_url + "/registrations")
        Select(browser.find_element(By.ID, "student_id")).select_by_visible_text("Asha Rahman (asha@example.com)")
        Select(browser.find_element(By.ID, "event_id")).select_by_visible_text(f"Selenium Workshop ({event_date})")
        browser.find_element(By.ID, "register").click()
        self.assertIn("Registration successful", self.message_text())
        self.assertIn("160.00", self.message_text())

        # 4. The report should show one registration
        browser.get(self.base_url + "/reports")
        self.assertIn("Registrations: 1", browser.find_element(By.ID, "totals").text)

        # 5. The notifications page should show the confirmation message
        browser.get(self.base_url + "/notifications")
        self.assertIn("Registration confirmed", browser.page_source)


if __name__ == "__main__":
    unittest.main()
