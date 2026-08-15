import unittest
from sqlalchemy import create_engine, inspect, text

from database.db import ensure_schema


class TestDatabaseSchemaMigration(unittest.TestCase):
    def test_adds_missing_user_columns_to_existing_sqlite_table(self):
        engine = create_engine("sqlite:///:memory:")
        with engine.begin() as conn:
            conn.execute(text("CREATE TABLE users (id INTEGER PRIMARY KEY, username VARCHAR(80), password_hash VARCHAR(255))"))
            conn.execute(text("CREATE TABLE login_activity (id INTEGER PRIMARY KEY, user_id INTEGER)"))
            conn.execute(text("CREATE TABLE attack_evidence (id INTEGER PRIMARY KEY, user_id INTEGER)"))

        ensure_schema(engine)

        inspector = inspect(engine)
        
        # Test 'users'
        columns_users = {col["name"] for col in inspector.get_columns("users")}
        self.assertIn("unblocked_by", columns_users)
        self.assertIn("unblocked_at", columns_users)
        self.assertIn("unblock_note", columns_users)

        # Test 'login_activity'
        columns_activity = {col["name"] for col in inspector.get_columns("login_activity")}
        self.assertIn("latitude", columns_activity)
        self.assertIn("longitude", columns_activity)
        self.assertIn("is_proxy", columns_activity)
        self.assertIn("risk_reasons", columns_activity)

        # Test 'attack_evidence'
        columns_evidence = {col["name"] for col in inspector.get_columns("attack_evidence")}
        self.assertIn("risk_reasons", columns_evidence)


if __name__ == "__main__":
    unittest.main()

