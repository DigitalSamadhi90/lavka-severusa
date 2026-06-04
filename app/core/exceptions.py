import logging
import traceback
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException


def setup_exception_handlers(app: FastAPI) -> None:
    """
    Регистрация глобальных обработчиков исключений для FastAPI.
     Любая ошибка логируется и возвращается в формате JSON.
    """

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        logging.warning(f"HTTP ошибка {exc.status_code} на {request.method} {request.url.path}: {exc.detail}")
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logging.warning(f"Ошибка валидации данных на {request.method} {request.url.path}: {exc.errors()}")
        return JSONResponse(
            status_code=422,
            content={
                "detail": "Ошибка валидации переданных данных.",
                "errors": exc.errors()
            },
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        # Логируем критическую ошибку с выводом всего traceback в лог-файл
        error_trace = traceback.format_exc()
        logging.error(f"Необработанное исключение при запросе {request.method} {request.url.path}:\n{error_trace}")
        
        return JSONResponse(
            status_code=500,
            content={"detail": "Внутренняя ошибка сервера. Пожалуйста, обратитесь к администратору."},
        )


async def logging_middleware(request: Request, call_next):
    """
    Middleware для автоматического логирования всех входящих HTTP-запросов и ответов.
    """
    logging.info(f"Входящий запрос: {request.method} {request.url.path}")
    try:
        response = await call_next(request)
        logging.info(f"Ответ отправлен: {request.method} {request.url.path} - Статус: {response.status_code}")
        return response
    except Exception as exc:
        # Исключение перехватится глобальным обработчиком, но здесь мы фиксируем факт падения в middleware
        logging.error(f"Сбой выполнения запроса: {request.method} {request.url.path}")
        raise exc