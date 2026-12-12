from unittest.mock import MagicMock

import pytest

from app.entity import Student
from app.service.impl.student_service_impl import StudentServiceImpl


# Проверка получения списка учеников
def test_find_all_students():

    db = MagicMock()

    service = StudentServiceImpl(db)

    student = Student(
        id=1,
        first_name="Мария",
        last_name="Петрова",
        email="maria@example.com",
        english_level="A2",
        role="STUDENT"
    )

    service.student_repository = MagicMock()

    service.student_repository.find_all.return_value = [
        student
    ]

    result = service.find_all()

    assert len(result) == 1
    assert result[0].first_name == "Мария"

    service.student_repository.find_all.assert_called_once()


# Проверка исключения администратора из списка учеников
def test_admin_excluded_from_students():

    service = StudentServiceImpl(MagicMock())

    student = Student(
        id=1,
        role="STUDENT"
    )

    admin = Student(
        id=2,
        role="ADMIN"
    )

    service.student_repository = MagicMock()

    service.student_repository.find_all.return_value = [
        student,
        admin
    ]

    result = service.find_all()

    assert len(result) == 1
    assert result[0].role == "STUDENT"


# Проверка поиска ученика
def test_find_student_by_id():

    service = StudentServiceImpl(MagicMock())

    student = Student(
        id=1,
        first_name="Мария",
        role="STUDENT"
    )

    service.student_repository = MagicMock()

    service.student_repository.find_by_id.return_value = student

    result = service.find_by_id(1)

    assert result is student

    service.student_repository.find_by_id.assert_called_once_with(1)


# Проверка отсутствующего ученика
def test_student_not_found():

    service = StudentServiceImpl(MagicMock())

    service.student_repository = MagicMock()

    service.student_repository.find_by_id.return_value = None

    result = service.find_by_id(999)

    assert result is None


# Проверка запрета повторяющегося email
def test_duplicate_email():

    db = MagicMock()

    service = StudentServiceImpl(db)

    service.student_repository = MagicMock()

    existing_student = Student(
        id=1,
        email="maria@example.com",
        role="STUDENT"
    )

    service.student_repository.find_by_email.return_value = (
        existing_student
    )

    new_student = Student(
        first_name="Анна",
        last_name="Иванова",
        email="maria@example.com",
        english_level="A2",
        role="STUDENT"
    )

    with pytest.raises(ValueError):
        service.save(new_student)

    service.student_repository.save.assert_not_called()