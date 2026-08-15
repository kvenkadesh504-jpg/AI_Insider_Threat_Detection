import unittest

from app import create_app
from database.db import db
from database.models import LoginActivity, User


class ChatbotFallbackTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()

        with self.app.app_context():
            db.drop_all()
            db.create_all()

            admin = User(
                full_name="Admin User",
                email="admin@example.com",
                username="admin",
                password_hash="hashed",
                role="admin",
            )
            blocked_user = User(
                full_name="Blocked User",
                email="blocked@example.com",
                username="blocked",
                password_hash="hashed",
                role="employee",
                is_blocked=True,
                blocked_reason="Repeated suspicious activity",
            )
            db.session.add_all([admin, blocked_user])
            db.session.commit()

            db.session.add(
                LoginActivity(
                    user_id=admin.id,
                    ip_address="203.0.113.10",
                    location="London",
                    risk_score=88.5,
                    risk_level="high",
                    created_at=None,
                )
            )
            db.session.commit()

    def test_missing_openai_key_uses_fallback_answer(self):
        with self.app.app_context():
            admin = User.query.filter_by(username="admin").first()

        with self.client.session_transaction() as session:
            session["_user_id"] = str(admin.id)
            session["_fresh"] = True

        response = self.client.post(
            "/chatbot/api/ask",
            json={"question": "How many high risk logins today?"},
        )

        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn("answer", data)
        self.assertIn("high-risk", data["answer"].lower())
        self.assertIn("1", data["answer"])


if __name__ == "__main__":
    unittest.main()
