from datetime import datetime, timedelta

import pytest

from app.entity import Student, Lesson, LessonStatus


# Регистрация нового пользователя
def test_register(client):

    response = client.post(
        "/api/auth/register",
        json={
            "first_name": "София",
            "last_name": "Тестова",
            "email": "register_test@example.com",
            "password": "RegisterTest123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["role"] == "STUDENT"
    assert data["email"] == "register_test@example.com"
    assert "password" not in data


# Запрет повторной регистрации
def test_duplicate_registration(
    client,
    test_student
):

    response = client.post(
        "/api/auth/register",
        json={
            "first_name": "Другой",
            "last_name": "Пользователь",
            "email": test_student.email,
            "password": "RegisterTest123"
        }
    )

    assert response.status_code in (400, 409)


# Запрет самостоятельного получения роли ADMIN
def test_register_cannot_become_admin(client):

    response = client.post(
        "/api/auth/register",
        json={
            "first_name": "Test",
            "last_name": "User",
            "email": "role_test@example.com",
            "password": "RegisterTest123",
            "role": "ADMIN"
        }
    )

    assert response.status_code == 201
    assert response.json()["role"] == "STUDENT"


# Вход администратора
def test_admin_login(client, test_admin):

    response = client.post(
        "/api/auth/login",
        data={
            "username": test_admin.email,
            "password": "AdminTest123",
            "grant_type": "password"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


# Неправильный пароль
def test_wrong_password(client, test_admin):

    response = client.post(
        "/api/auth/login",
        data={
            "username": test_admin.email,
            "password": "WrongPassword",
            "grant_type": "password"
        }
    )

    assert response.status_code == 401


# Вход несуществующего пользователя
def test_unknown_user(client):

    response = client.post(
        "/api/auth/login",
        data={
            "username": "unknown@example.com",
            "password": "UnknownPassword123",
            "grant_type": "password"
        }
    )

    assert response.status_code == 401


# Запрет доступа без токена
@pytest.mark.parametrize(
    "url",
    [
        "/api/students",
        "/api/teachers",
        "/api/groups",
        "/api/subscriptions",
        "/api/lessons",
        "/api/profile",
        "/api/auth/me"
    ]
)
def test_unauthorized_access(client, url):

    response = client.get(url)

    assert response.status_code == 401


# Проверка недействительного токена
def test_invalid_token_api(client):

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": "Bearer invalid_token"
        }
    )

    assert response.status_code == 401


# Проверка профиля администратора
def test_admin_profile(
    client,
    admin_headers
):

    response = client.get(
        "/api/auth/me",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["role"] == "ADMIN"


# Проверка прав администратора
def test_admin_allowed(
    client,
    admin_headers
):

    response = client.get(
        "/api/auth/admin-check",
        headers=admin_headers
    )

    assert response.status_code == 200


# Запрет доступа ученику
@pytest.mark.parametrize(
    "url",
    [
        "/api/students",
        "/api/teachers",
        "/api/groups",
        "/api/subscriptions",
        "/api/lessons",
        "/api/auth/admin-check"
    ]
)
def test_student_forbidden(
    client,
    student_headers,
    url
):

    response = client.get(
        url,
        headers=student_headers
    )

    assert response.status_code == 403


# Проверка личного кабинета ученика
def test_student_profile(
    client,
    student_headers,
    test_student
):

    response = client.get(
        "/api/profile",
        headers=student_headers
    )

    assert response.status_code == 200

    assert response.json()["id"] == test_student.id
    assert "password" not in response.json()


# Проверка своей группы
def test_student_group(
    client,
    student_headers,
    test_group
):

    response = client.get(
        "/api/profile/group",
        headers=student_headers
    )

    assert response.status_code == 200

    assert response.json()["id"] == test_group.id


# Проверка доступа только к своим абонементам
def test_student_subscriptions(
    client,
    student_headers,
    db_session,
    test_student,
    test_subscription
):

    from app.entity import Subscription

    other_student = Student(
        first_name="Другой",
        last_name="Ученик",
        email="other_student@example.com",
        password="DISABLED_TEST_ACCOUNT",
        english_level="A2",
        role="STUDENT"
    )

    db_session.add(other_student)
    db_session.flush()

    other_subscription = Subscription(
        name="Other subscription",
        price=test_subscription.price,
        total_lessons=8,
        remaining_lessons=8,
        start_date=test_subscription.start_date,
        end_date=test_subscription.end_date,
        status=test_subscription.status,
        student_id=other_student.id
    )

    db_session.add(other_subscription)
    db_session.flush()

    response = client.get(
        "/api/profile/subscriptions",
        headers=student_headers
    )

    assert response.status_code == 200

    subscriptions = response.json()

    assert len(subscriptions) == 1

    assert subscriptions[0]["id"] == test_subscription.id

    assert all(
        item["student_id"] == test_student.id
        for item in subscriptions
    )


# Проверка расписания ученика
def test_student_lessons(
    client,
    student_headers,
    db_session,
    test_group
):

    lesson = Lesson(
        topic="Test Grammar",
        start_time=datetime.now() + timedelta(days=1),
        duration_minutes=90,
        status=LessonStatus.SCHEDULED,
        group_id=test_group.id
    )

    db_session.add(lesson)
    db_session.flush()

    response = client.get(
        "/api/profile/lessons",
        headers=student_headers
    )

    assert response.status_code == 200

    assert any(
        item["id"] == lesson.id
        for item in response.json()
    )

    assert all(
        item["group_id"] == test_group.id
        for item in response.json()
    )


# Запрет самостоятельного списания занятий
def test_student_cannot_use_lesson(
    client,
    student_headers,
    test_subscription,
    db_session
):

    before = test_subscription.remaining_lessons

    response = client.post(
        f"/api/subscriptions/{test_subscription.id}/use-lesson",
        headers=student_headers
    )

    assert response.status_code == 403

    db_session.refresh(test_subscription)

    assert test_subscription.remaining_lessons == before


# Проверка выхода из системы
def test_logout(
    client,
    admin_headers
):

    response = client.post(
        "/api/auth/logout",
        headers=admin_headers
    )

    assert response.status_code == 200

    response = client.get(
        "/api/auth/me",
        headers=admin_headers
    )

    assert response.status_code == 401


# Проверка выхода без авторизации
def test_logout_without_token(client):

    response = client.post("/api/auth/logout")

    assert response.status_code == 401
    