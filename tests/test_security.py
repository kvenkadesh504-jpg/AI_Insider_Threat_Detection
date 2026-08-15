import unittest
from utils.validators import is_valid_email, is_valid_username, is_strong_password


class TestValidators(unittest.TestCase):
    def test_valid_email(self):
        self.assertTrue(is_valid_email("user@company.com"))
        self.assertFalse(is_valid_email("not-an-email"))

    def test_valid_username(self):
        self.assertTrue(is_valid_username("john_doe1"))
        self.assertFalse(is_valid_username("ab"))

    def test_strong_password(self):
        self.assertTrue(is_strong_password("Str0ng!Pass"))
        self.assertFalse(is_strong_password("weakpass"))
        self.assertFalse(is_strong_password("NoDigits!"))


if __name__ == "__main__":
    unittest.main()
