from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppException(Exception):
    """
    Base application exception.
    """

    def __init__(
        self,
        message: str,
        status_code: int = 400,
    ):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class ResourceNotFoundException(AppException):
    """
    Raised when a requested resource does not exist.
    """

    def __init__(self, message: str):
        super().__init__(message, status_code=404)


class UnauthorizedException(AppException):
    """
    Raised when authentication fails.
    """

    def __init__(self, message: str):
        super().__init__(message, status_code=401)


class ForbiddenException(AppException):
    """
    Raised when a user lacks permission.
    """

    def __init__(self, message: str):
        super().__init__(message, status_code=403)


def register_exception_handlers(app: FastAPI) -> None:
    """
    Register all global exception handlers.
    """

    @app.exception_handler(AppException)
    async def app_exception_handler(
        request: Request,
        exc: AppException,
    ):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "message": exc.message,
                },
            },
        )