import time

class LogRequestMiddleware:
    def __init__(self, get_request):
        self.get_response = get_request

    def __call__(self, request):
        print(f"Yangi so'rov: {request.path}")
        start = time.time()
        print(f"So'rov vaqti: {start}")
        response = self.get_response(request)
        print(f"Javob vaqti: {time.time() - start:.2f} sekund")
        return response