import unittest

from app import app


class HealthTest(unittest.TestCase):
    def test_health(self):
        r = app.test_client().get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["status"], "ok")


if __name__ == "__main__":
    unittest.main()
