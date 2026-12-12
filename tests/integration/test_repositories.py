from app.entity import Student

from app.repository.student_repository import StudentRepository
from app.repository.teacher_repository import TeacherRepository
from app.repository.group_repository import GroupRepository
from app.repository.subscription_repository import SubscriptionRepository


# Проверка создания ученика
def test_create_student(db_session):

    repository = StudentRepository(db_session)

    student = Student(
        first_name="Александр",
        last_name="Тестов",
        email="alex_test@example.com",
        password="DISABLED_TEST_ACCOUNT",
        english_level="B1",
        role="STUDENT"
    )

    result = repository.save(student)

    assert result.id is not None
    assert result.email == "alex_test@example.com"


# Поиск ученика по ID
def test_find_student_by_id(db_session, test_student):

    repository = StudentRepository(db_session)

    result = repository.find_by_id(test_student.id)

    assert result is not None
    assert result.id == test_student.id


# Поиск ученика по электронной почте
def test_find_student_by_email(db_session, test_student):

    repository = StudentRepository(db_session)

    result = repository.find_by_email(
        test_student.email
    )

    assert result is not None
    assert result.id == test_student.id


# Поиск несуществующего ученика
def test_student_not_found(db_session):

    repository = StudentRepository(db_session)

    result = repository.find_by_id(-1)

    assert result is None


# Изменение данных ученика
def test_update_student(db_session, test_student):

    repository = StudentRepository(db_session)

    test_student.first_name = "София"

    repository.save(test_student)

    result = repository.find_by_id(test_student.id)

    assert result.first_name == "София"


# Удаление ученика
# Удаление ученика
def test_delete_student(db_session, test_student):

    repository = StudentRepository(db_session)

    student_id = test_student.id

    repository.delete_by_id(student_id)

    result = repository.find_by_id(student_id)

    assert result is None


# Поиск преподавателя по email
def test_find_teacher(db_session, test_teacher):

    repository = TeacherRepository(db_session)

    result = repository.find_by_email(
        test_teacher.email
    )

    assert result is not None
    assert result.id == test_teacher.id


# Поиск групп преподавателя
def test_find_teacher_groups(
    db_session,
    test_teacher,
    test_group
):

    repository = GroupRepository(db_session)

    groups = repository.find_by_teacher_id(
        test_teacher.id
    )

    assert any(
        group.id == test_group.id
        for group in groups
    )


# Поиск учеников конкретной группы
def test_find_students_by_group(
    db_session,
    test_student,
    test_group
):

    repository = StudentRepository(db_session)

    students = repository.find_by_group_id(
        test_group.id
    )

    assert any(
        student.id == test_student.id
        for student in students
    )


# Проверка поиска абонементов ученика
def test_find_student_subscriptions(
    db_session,
    test_student,
    test_subscription
):

    repository = SubscriptionRepository(db_session)

    subscriptions = repository.find_by_student_id(
        test_student.id
    )

    assert any(
        subscription.id == test_subscription.id
        for subscription in subscriptions
    )