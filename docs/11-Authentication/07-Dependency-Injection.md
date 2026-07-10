Dependency Injection

FastAPI injects dependencies into routes.

Database sessions are created before the request.

The route receives the session.

After the request completes, the session is automatically closed.