from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.entity import Student, SubscriptionStatus

from app.service.impl.student_service_impl import (
    StudentServiceImpl
)

from app.service.impl.subscription_service_impl import (
    SubscriptionServiceImpl
)


# Создание нового ученика
def test_save_student(db_session):

    service = StudentServiceImpl(db_session)

    student = Student(
        first_name="Александр",
        last_name="Тестов",
        email="new_student@example.com",
        password="DISABLED_TEST_ACCOUNT",
        english_level="A2",
        role="STUDENT"
    )

    result = service.save(student)

    assert result.id is not None
    assert result.email == "new_student@example.com"


# Запрет повторяющегося email
def test_duplicate_student_email(
    db_session,
    test_student
):

    service = StudentServiceImpl(db_session)

    student = Student(
        first_name="Другой",
        last_name="Ученик",
        email=test_student.email,
        password="DISABLED_TEST_ACCOUNT",
        english_level="A2",
        role="STUDENT"
    )

    with pytest.raises(ValueError):
        service.save(student)


# Запрет записи в несуществующую группу
def test_nonexistent_group(db_session):

    service = StudentServiceImpl(db_session)

    student = Student(
        first_name="Александр",
        last_name="Тестов",
        email="unknown_group@example.com",
        password="DISABLED_TEST_ACCOUNT",
        english_level="A2",
        role="STUDENT",
        group_id=-1
    )

    with pytest.raises(ValueError):
        service.save(student)


# Проверка соответствия уровня ученика группе
def test_wrong_english_level(
    db_session,
    test_group
):

    service = StudentServiceImpl(db_session)

    student = Student(
        first_name="Александр",
        last_name="Тестов",
        email="wrong_level@example.com",
        password="DISABLED_TEST_ACCOUNT",
        english_level="B2",
        role="STUDENT",
        group_id=test_group.id
    )

    with pytest.raises(ValueError):
        service.save(student)


# Проверка ограничения вместимости группы
def test_group_capacity(
    db_session,
    test_student,
    test_group
):

    service = StudentServiceImpl(db_session)

    second_student = Student(
        first_name="Второй",
        last_name="Ученик",
        email="second@example.com",
        password="DISABLED_TEST_ACCOUNT",
        english_level="A2",
        role="STUDENT",
        group_id=test_group.id
    )

    service.save(second_student)

    third_student = Student(
        first_name="Третий",
        last_name="Ученик",
        email="third@example.com",
        password="DISABLED_TEST_ACCOUNT",
        english_level="A2",
        role="STUDENT",
        group_id=test_group.id
    )

    with pytest.raises(ValueError):
        service.save(third_student)


# Проверка списания одного занятия
def test_use_lesson(
    db_session,
    test_subscription
):

    service = SubscriptionServiceImpl(db_session)

    before = test_subscription.remaining_lessons

    service.use_lesson(test_subscription.id)

    db_session.refresh(test_subscription)

    assert test_subscription.remaining_lessons == before - 1


# Проверка списания последнего занятия
def test_complete_subscription(
    db_session,
    test_subscription
):

    service = SubscriptionServiceImpl(db_session)

    test_subscription.remaining_lessons = 1

    db_session.flush()

    service.use_lesson(test_subscription.id)

    db_session.refresh(test_subscription)

    assert test_subscription.remaining_lessons == 0

    assert (
        test_subscription.status
        == SubscriptionStatus.COMPLETED
    )


# Запрет использования просроченного абонемента
def test_use_expired_subscription(
    db_session,
    test_subscription
):

    service = SubscriptionServiceImpl(db_session)

    test_subscription.start_date = (
        date.today() - timedelta(days=60)
    )

    test_subscription.end_date = (
        date.today() - timedelta(days=1)
    )

    test_subscription.status = SubscriptionStatus.EXPIRED

    db_session.flush()

    with pytest.raises(ValueError):
        service.use_lesson(test_subscription.id)


# Запрет отрицательной стоимости абонемента
def test_negative_subscription_price(
    db_session,
    test_subscription
):

    service = SubscriptionServiceImpl(db_session)

    test_subscription.price = Decimal("-1000.00")

    with pytest.raises(ValueError):
        service.save(test_subscription)


# Проверка обновления просроченных абонементов
def test_update_expired_subscriptions(
    db_session,
    test_subscription
):

    service = SubscriptionServiceImpl(db_session)

    test_subscription.start_date = (
        date.today() - timedelta(days=60)
    )

    test_subscription.end_date = (
        date.today() - timedelta(days=1)
    )

    test_subscription.status = SubscriptionStatus.ACTIVE

    db_session.flush()

    service.update_expired_subscriptions()

    db_session.refresh(test_subscription)

    assert (
        test_subscription.status
        == SubscriptionStatus.EXPIRED
    )