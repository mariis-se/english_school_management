# Проверка главной страницы
def test_home(client):

    response = client.get("/")

    assert response.status_code == 200


# Получение всех учеников
def test_get_students(
    client,
    admin_headers,
    test_student
):

    response = client.get(
        "/api/students",
        headers=admin_headers
    )

    assert response.status_code == 200

    students = response.json()

    assert isinstance(students, list)

    assert any(
        student["id"] == test_student.id
        for student in students
    )

    for student in students:
        assert "password" not in student


# Получение конкретного ученика
def test_get_student(
    client,
    admin_headers,
    test_student
):

    response = client.get(
        f"/api/students/{test_student.id}",
        headers=admin_headers
    )

    assert response.status_code == 200

    assert response.json()["email"] == test_student.email


# Получение несуществующего ученика
def test_get_missing_student(
    client,
    admin_headers
):

    response = client.get(
        "/api/students/999999",
        headers=admin_headers
    )

    assert response.status_code == 404


# Создание ученика
def test_create_student_api(
    client,
    admin_headers
):

    response = client.post(
        "/api/students",
        headers=admin_headers,
        json={
            "first_name": "София",
            "last_name": "Тестова",
            "email": "sofia_test@example.com",
            "phone": None,
            "english_level": "B1",
            "group_id": None
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["email"] == "sofia_test@example.com"
    assert "password" not in data


# Изменение ученика
def test_update_student_api(
    client,
    admin_headers,
    test_student
):

    response = client.put(
        f"/api/students/{test_student.id}",
        headers=admin_headers,
        json={
            "first_name": "София",
            "last_name": "Тестова",
            "email": test_student.email,
            "phone": None,
            "english_level": "A2",
            "group_id": test_student.group_id
        }
    )

    assert response.status_code == 200
    assert response.json()["first_name"] == "София"


# Удаление ученика
def test_delete_student_api(
    client,
    admin_headers,
    test_student
):

    student_id = test_student.id

    response = client.delete(
        f"/api/students/{student_id}",
        headers=admin_headers
    )

    assert response.status_code == 204

    response = client.get(
        f"/api/students/{student_id}",
        headers=admin_headers
    )

    assert response.status_code == 404


# Проверка неправильных входных данных
def test_invalid_student_api(
    client,
    admin_headers
):

    response = client.post(
        "/api/students",
        headers=admin_headers,
        json={
            "first_name": "София",
            "last_name": "Тестова",
            "email": "incorrect_email",
            "english_level": "A2"
        }
    )

    assert response.status_code == 422


# Получение преподавателей
def test_get_teachers(
    client,
    admin_headers,
    test_teacher
):

    response = client.get(
        "/api/teachers",
        headers=admin_headers
    )

    assert response.status_code == 200

    assert any(
        teacher["id"] == test_teacher.id
        for teacher in response.json()
    )


# Получение групп
def test_get_groups(
    client,
    admin_headers,
    test_group
):

    response = client.get(
        "/api/groups",
        headers=admin_headers
    )

    assert response.status_code == 200

    assert any(
        group["id"] == test_group.id
        for group in response.json()
    )


# Получение абонементов
def test_get_subscriptions(
    client,
    admin_headers,
    test_subscription
):

    response = client.get(
        "/api/subscriptions",
        headers=admin_headers
    )

    assert response.status_code == 200

    assert any(
        subscription["id"] == test_subscription.id
        for subscription in response.json()
    )


# Списание занятия через API
def test_use_lesson_api(
    client,
    admin_headers,
    test_subscription
):

    before = test_subscription.remaining_lessons

    response = client.post(
        f"/api/subscriptions/{test_subscription.id}/use-lesson",
        headers=admin_headers
    )

    assert response.status_code == 200

    assert response.json()["remaining_lessons"] == before - 1


# Получение занятий
def test_get_lessons(
    client,
    admin_headers
):

    response = client.get(
        "/api/lessons",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)