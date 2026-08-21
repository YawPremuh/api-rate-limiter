import time

class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_ms = window_seconds * 1000
        self.request_logs = {}

    def allow_request(self, user_id: str) -> bool:
        current_time_ms = int(time.time() * 1000)
        window_start_ms = current_time_ms - self.window_ms
        
        timestamps = self.request_logs.get(user_id, [])
        timestamps = [timestamp for timestamp in timestamps if timestamp > window_start_ms]

        if len(timestamps) >= self.max_requests:
            self.request_logs[user_id] = timestamps
            return False

        timestamps.append(current_time_ms)
        self.request_logs[user_id] = timestamps
        return True
