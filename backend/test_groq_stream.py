from app.ai.providers.groq_provider import GroqProvider
from app.ai.types import ChatRequest

provider = GroqProvider()

request = ChatRequest(
    messages=[
        {
            "role": "system",
            "content": "You are a helpful assistant.",
        },
        {
            "role": "user",
            "content": "Count from 1 to 5 slowly.",
        },
    ],
    model="llama-3.3-70b-versatile",
    temperature=0,
)

for chunk in provider.stream_generate(request):
    print(chunk, end="", flush=True)