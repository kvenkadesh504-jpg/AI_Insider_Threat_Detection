import unittest
from app import create_app
from database.db import db, bcrypt
from database.models import User


class TestDatabaseModels(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.drop_all()

    def test_create_user(self):
        with self.app.app_context():
            u = User(
                full_name="Jane Doe", email="jane@company.com", username="janedoe",
                password_hash=bcrypt.generate_password_hash("Pass123!").decode("utf-8"),
                role="employee",
            )
            db.session.add(u)
            db.session.commit()

            fetched = User.query.filter_by(username="janedoe").first()
            self.assertIsNotNone(fetched)
            self.assertEqual(fetched.email, "jane@company.com")
            self.assertFalse(fetched.is_blocked)


if __name__ == "__main__":
    unittest.main()
