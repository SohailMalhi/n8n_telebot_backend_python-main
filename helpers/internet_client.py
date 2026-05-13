# This file exports an http client which will log all http requests to openai in the console

import httpx

def log_request(request):
    print("📡 RAW OpenAI HTTP request:")
    print(f"🔸 Method: {request.method}")
    print(f"🔸 URL: {request.url}")
    print(f"🔸 Body: {request.content.decode() if request.content else None}")

transport = httpx.HTTPTransport()

client = httpx.Client(
    transport=transport,
    # event_hooks={"request": [log_request]}
)
