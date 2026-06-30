from flask import jsonify


class AppError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class BadRequestError(AppError):
    pass


class NotFoundError(AppError):
    pass


class ConflictError(AppError):
    pass


class UnauthorizedError(AppError):
    pass


class ForbiddenError(AppError):
    pass


class UnsupportedMediaError(AppError):
    pass


class FileTooLargeError(AppError):
    pass


class UnprocessableError(AppError):
    pass


class DatabaseError(AppError):
    pass


_STATUS_MAP: dict[type[AppError], int] = {
    BadRequestError: 400,
    NotFoundError: 404,
    ConflictError: 409,
    UnauthorizedError: 401,
    ForbiddenError: 403,
    UnsupportedMediaError: 415,
    FileTooLargeError: 413,
    UnprocessableError: 422,
    DatabaseError: 500,
}


def app_error_handler(exc: AppError):
    status_code = _STATUS_MAP.get(type(exc), 500)
    return jsonify({"detail": exc.message}), status_code


def register_exception_handlers(app) -> None:
    app.register_error_handler(AppError, app_error_handler)
