import unittest

from rate_limiter import SlidingWindowRateLimiter


class FakeClock:
    def __init__(self) -> None:
        self.now = 0

    def __call__(self) -> int:
        return self.now

    def advance(self, milliseconds: int) -> None:
        self.now += milliseconds * 1_000_000


class SlidingWindowRateLimiterTests(unittest.TestCase):
    def test_allows_requests_under_limit(self):
        limiter = SlidingWindowRateLimiter(3, 1)
        self.assertEqual(
            [limiter.check("alice").allowed for _ in range(3)],
            [True, True, True],
        )

    def test_rejects_requests_over_limit(self):
        limiter = SlidingWindowRateLimiter(2, 1)
        limiter.check("alice")
        limiter.check("alice")
        result = limiter.check("alice")
        self.assertFalse(result.allowed)
        self.assertEqual(result.remaining, 0)

    def test_limits_users_independently(self):
        limiter = SlidingWindowRateLimiter(1, 1)
        self.assertTrue(limiter.check("alice").allowed)
        self.assertFalse(limiter.check("alice").allowed)
        self.assertTrue(limiter.check("bob").allowed)

    def test_expired_requests_leave_window(self):
        clock = FakeClock()
        limiter = SlidingWindowRateLimiter(1, 1, clock_ns=clock)
        self.assertTrue(limiter.check("alice").allowed)
        clock.advance(1_000)
        self.assertTrue(limiter.check("alice").allowed)

    def test_rejects_invalid_request_limits(self):
        for max_requests in (0, -1):
            with self.subTest(max_requests=max_requests):
                with self.assertRaises(ValueError):
                    SlidingWindowRateLimiter(max_requests, 1)


if __name__ == "__main__":
    unittest.main()
