import unittest
from unittest.mock import patch
from rate_limiter import RateLimiter

class RateLimiterTests(unittest.TestCase):
    @patch("rate_limiter.time.time", return_value=100.0)
    def test_allows_requests_under_limit(self, mock_time):
        limiter = RateLimiter(max_requests=2, window_seconds=10)

        self.assertTrue(limiter.allow_request("user-1"))
        self.assertTrue(limiter.allow_request("user-1"))

    @patch("rate_limiter.time.time", return_value=100.0)
    def test_blocks_requests_over_limit(self, mock_time):
        limiter = RateLimiter(max_requests=2, window_seconds=10)

        limiter.allow_request("user-1")
        limiter.allow_request("user-1")

        self.assertFalse(limiter.allow_request("user-1"))

    @patch("rate_limiter.time.time", return_value=100.0)
    def test_tracks_users_separately(self, mock_time):
        limiter = RateLimiter(max_requests=1, window_seconds=10)

        self.assertTrue(limiter.allow_request("user-1"))
        self.assertFalse(limiter.allow_request("user-1"))
        self.assertTrue(limiter.allow_request("user-2"))

    @patch("rate_limiter.time.time", side_effect=[100.0, 111.0])
    def test_allows_requests_after_window_expires(self, mock_time):
        limiter = RateLimiter(max_requests=1, window_seconds=10)

        self.assertTrue(limiter.allow_request("user-1"))
        self.assertTrue(limiter.allow_request("user-1"))

if __name__ == "__main__":
    unittest.main()
