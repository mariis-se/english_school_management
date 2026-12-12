from datetime import date, datetime
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.dto.student_dto import CreateStudentDTO
from app.dto.teacher_dto import CreateTeacherDTO
from app.dto.group_dto import CreateGroupDTO
from app.dto.subscription_dto import CreateSubscriptionDTO
from app.dto.lesson_dto import CreateLessonDTO
from app.dto.auth_dto import RegisterDTO


# Проверка корректных данных ученика
def test_valid_student():

    student = CreateStudentDTO(
        first_name="Мария",
        last_name="Петрова",
        email="maria@example.com",
        phone=None,
        english_level="A2",
        group_id=None
    )

    assert student.first_name == "Мария"
    assert student.english_level == "A2"


# Проверка некорректного email
def test_invalid_student_email():

    with pytest.raises(ValidationError):

        CreateStudentDTO(
            first_name="Мария",
            last_name="Петрова",
            email="incorrect_email",
            phone=None,
            english_level="A2",
            group_id=None
        )


# Проверка несуществующего уровня английского
def test_invalid_english_level():

    with pytest.raises(ValidationError):

        CreateStudentDTO(
            first_name="Мария",
            last_name="Петрова",
            email="maria@example.com",
            phone=None,
            english_level="D5",
            group_id=None
        )


# Проверка отрицательного ID группы
def test_invalid_student_group():

    with pytest.raises(ValidationError):

        CreateStudentDTO(
            first_name="Мария",
            last_name="Петрова",
            email="maria@example.com",
            phone=None,
            english_level="A2",
            group_id=-1
        )


# Проверка отрицательного стажа преподавателя
def test_invalid_teacher_experience():

    with pytest.raises(ValidationError):

        CreateTeacherDTO(
            first_name="Анна",
            last_name="Иванова",
            email="anna@example.com",
            phone=None,
            qualification="English teacher",
            experience_years=-5
        )


# Проверка некорректного размера группы
def test_invalid_group_size():

    with pytest.raises(ValidationError):

        CreateGroupDTO(
            name="English A2",
            english_level="A2",
            lesson_type="GROUP",
            max_students=0,
            classroom="101",
            teacher_id=1
        )


# Проверка размера индивидуальной группы
def test_invalid_individual_group():

    with pytest.raises(ValidationError):

        CreateGroupDTO(
            name="Individual B2",
            english_level="B2",
            lesson_type="INDIVIDUAL",
            max_students=5,
            classroom="102",
            teacher_id=1
        )


# Проверка корректного абонемента
def test_valid_subscription():

    subscription = CreateSubscriptionDTO(
        name="8 lessons",
        price=Decimal("8000.00"),
        total_lessons=8,
        start_date=date(2026, 12, 1),
        end_date=date(2027, 1, 1),
        student_id=1
    )

    assert subscription.total_lessons == 8
    assert subscription.price == Decimal("8000.00")


# Проверка отрицательной стоимости
def test_negative_subscription_price():

    with pytest.raises(ValidationError):

        CreateSubscriptionDTO(
            name="8 lessons",
            price=Decimal("-1000.00"),
            total_lessons=8,
            start_date=date(2026, 12, 1),
            end_date=date(2027, 1, 1),
            student_id=1
        )


# Проверка количества занятий
def test_invalid_subscription_lessons():

    with pytest.raises(ValidationError):

        CreateSubscriptionDTO(
            name="8 lessons",
            price=Decimal("8000.00"),
            total_lessons=0,
            start_date=date(2026, 12, 1),
            end_date=date(2027, 1, 1),
            student_id=1
        )


# Проверка дат действия абонемента
def test_invalid_subscription_dates():

    with pytest.raises(ValidationError):

        CreateSubscriptionDTO(
            name="8 lessons",
            price=Decimal("8000.00"),
            total_lessons=8,
            start_date=date(2027, 1, 1),
            end_date=date(2026, 12, 1),
            student_id=1
        )


# Проверка длительности занятия
def test_invalid_lesson_duration():

    with pytest.raises(ValidationError):

        CreateLessonDTO(
            topic="English Grammar",
            start_time=datetime(2027, 1, 1, 12, 0),
            duration_minutes=0,
            group_id=1
        )


# Проверка слишком короткого пароля
def test_short_registration_password():

    with pytest.raises(ValidationError):

        RegisterDTO(
            first_name="Мария",
            last_name="Петрова",
            email="maria@example.com",
            password="123"
        )


# Проверка корректной регистрации
def test_valid_registration():

    user = RegisterDTO(
        first_name="Мария",
        last_name="Петрова",
        email="maria@example.com",
        password="TestPassword123"
    )

    assert user.email == "maria@example.com"
    assert user.first_name == "Мария"