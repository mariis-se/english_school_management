import os

import pytest

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session

from app.config.base import Base
import app.entity
from datetime import date, timedelta
from decimal import Decimal

from fastapi.testclient import TestClient

from app.main import app
from app.config.database import get_db
from app.security.security import hash_password

from app.entity import (
    Student,
    Teacher,
    Group,
    Subscription,
    SubscriptionStatus
)

load_dotenv()


# Подключение к тестовой базе
@pytest.fixture(scope="session")
def test_engine():

    test_db_name = os.getenv("TEST_DB_NAME")

    # Защита основной базы данных
    if test_db_name != "english_school_test_db":
        raise RuntimeError(
            "Неправильно указана тестовая база данных"
        )

    if test_db_name == os.getenv("DB_NAME"):
        raise RuntimeError(
            "Нельзя использовать основную базу для тестирования"
        )

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=test_db_name
    )

    engine = create_engine(
        database_url,
        echo=False
    )

    try:

        # Проверяем фактическое имя базы
        with engine.connect() as connection:

            actual_db = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if actual_db != "english_school_test_db":
                raise RuntimeError(
                    "Подключение выполнено не к тестовой базе"
                )

        # Создание таблиц
        Base.metadata.create_all(bind=engine)

        yield engine

    finally:
        engine.dispose()


# Отдельная сессия для каждого теста
@pytest.fixture
def db_session(test_engine):

    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        autoflush=False,
        join_transaction_mode="create_savepoint"
    )

    try:
        yield session

    finally:
        session.close()
        transaction.rollback()
        connection.close()

# Создание тестового преподавателя
@pytest.fixture
def test_teacher(db_session):

    teacher = Teacher(
        first_name="Анна",
        last_name="Тестова",
        email="teacher_test@example.com",
        phone=None,
        qualification="English teacher",
        experience_years=5
    )

    db_session.add(teacher)
    db_session.flush()

    return teacher


# Создание тестовой группы
@pytest.fixture
def test_group(db_session, test_teacher):

    group = Group(
        name="Test English A2",
        english_level="A2",
        lesson_type="GROUP",
        max_students=2,
        classroom="101",
        teacher_id=test_teacher.id
    )

    db_session.add(group)
    db_session.flush()

    return group


# Создание тестового ученика
@pytest.fixture
def test_student(db_session, test_group):

    student = Student(
        first_name="Мария",
        last_name="Тестова",
        email="student_test@example.com",
        phone=None,
        password="DISABLED_TEST_ACCOUNT",
        english_level="A2",
        role="STUDENT",
        group_id=test_group.id
    )

    db_session.add(student)
    db_session.flush()

    return student


# Создание тестового абонемента
@pytest.fixture
def test_subscription(db_session, test_student):

    subscription = Subscription(
        name="Test subscription",
        price=Decimal("8000.00"),
        total_lessons=8,
        remaining_lessons=8,
        start_date=date.today() - timedelta(days=1),
        end_date=date.today() + timedelta(days=30),
        status=SubscriptionStatus.ACTIVE,
        student_id=test_student.id
    )

    db_session.add(subscription)
    db_session.flush()

    return subscription

# Тестовый HTTP-клиент
@pytest.fixture
def client(db_session):

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:

        with TestClient(app) as test_client:
            yield test_client

    finally:

        app.dependency_overrides.pop(get_db, None)


# Тестовый администратор
@pytest.fixture
def test_admin(db_session):

    admin = Student(
        first_name="Test",
        last_name="Admin",
        email="admin_test@example.com",
        password=hash_password("AdminTest123"),
        english_level="C2",
        role="ADMIN",
        group_id=None
    )

    db_session.add(admin)
    db_session.flush()

    return admin


# Авторизация администратора
@pytest.fixture
def admin_headers(client, test_admin):

    response = client.post(
        "/api/auth/login",
        data={
            "username": test_admin.email,
            "password": "AdminTest123",
            "grant_type": "password"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


# Авторизация ученика
@pytest.fixture
def student_headers(client, db_session, test_student):

    test_student.password = hash_password("StudentTest123")

    db_session.flush()

    response = client.post(
        "/api/auth/login",
        data={
            "username": test_student.email,
            "password": "StudentTest123",
            "grant_type": "password"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }