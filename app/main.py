from fastapi import FastAPI, Depends

from app.controller.student_controller import router as student_router
from app.controller.teacher_controller import router as teacher_router
from app.controller.group_controller import router as group_router
from app.controller.subscription_controller import router as subscription_router
from app.controller.lesson_controller import router as lesson_router
from app.controller.auth_controller import router as auth_router
from app.controller.profile_controller import router as profile_router

from app.security.dependencies import require_admin
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI(
    title="English School Management System",
    description="REST API для управления школой английского языка",
    version="1.1.0"
)


# Контроллеры, доступные только администратору

app.include_router(
    student_router,
    dependencies=[Depends(require_admin)]
)

app.include_router(
    teacher_router,
    dependencies=[Depends(require_admin)]
)

app.include_router(
    group_router,
    dependencies=[Depends(require_admin)]
)

app.include_router(
    subscription_router,
    dependencies=[Depends(require_admin)]
)

app.include_router(
    lesson_router,
    dependencies=[Depends(require_admin)]
)


# Контроллер аутентификации

app.include_router(auth_router)
app.include_router(profile_router)


@app.get("/")
def home():
    return {
        "message": "English School Management System is running"
    }

# Подключение фронтенда

FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"

app.mount(
    "/frontend",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="frontend"
)


@app.get("/site", include_in_schema=False)
def frontend_page():
    return FileResponse(FRONTEND_DIR / "index.html")