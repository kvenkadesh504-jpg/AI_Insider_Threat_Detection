import unittest
from app import create_app
from database.db import db


class TestLoginFlow(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.drop_all()

    def test_register_and_login_page_load(self):
        resp = self.client.get("/register")
        self.assertEqual(resp.status_code, 200)
        resp = self.client.get("/login")
        self.assertEqual(resp.status_code, 200)

    def test_register_new_user(self):
        resp = self.client.post("/register", data={
            "full_name": "Test User",
            "email": "test@company.com",
            "username": "testuser",
            "department": "QA",
            "password": "Str0ng!Pass",
            "confirm_password": "Str0ng!Pass",
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)


if __name__ == "__main__":
    unittest.main()
