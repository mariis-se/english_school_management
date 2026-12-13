from datetime import datetime, timedelta

from app.entity import Teacher, Group, Lesson, LessonStatus

from app.service.impl.teacher_service_impl import TeacherServiceImpl
from app.service.impl.group_service_impl import GroupServiceImpl
from app.service.impl.lesson_service_impl import LessonServiceImpl

from app.repository.lesson_repository import LessonRepository


# Проверка создания преподавателя через сервис
def test_save_teacher(db_session):

    service = TeacherServiceImpl(db_session)

    teacher = Teacher(
        first_name="Анна",
        last_name="Тестова",
        email="new_teacher@example.com",
        qualification="English teacher",
        experience_years=5
    )

    result = service.save(teacher)

    assert result.id is not None
    assert result.email == "new_teacher@example.com"


# Проверка создания группы через сервис
def test_save_group(db_session, test_teacher):

    service = GroupServiceImpl(db_session)

    group = Group(
        name="New English A2",
        english_level="A2",
        lesson_type="GROUP",
        max_students=8,
        classroom="101",
        teacher_id=test_teacher.id
    )

    result = service.save(group)

    assert result.id is not None
    assert result.teacher_id == test_teacher.id
    assert result.max_students == 8


# Проверка создания занятия через сервис
def test_save_lesson(db_session, test_group):

    service = LessonServiceImpl(db_session)

    lesson = Lesson(
        topic="English Grammar",
        start_time=datetime.now() + timedelta(days=1),
        duration_minutes=90,
        status=LessonStatus.SCHEDULED,
        group_id=test_group.id
    )

    result = service.save(lesson)

    assert result.id is not None
    assert result.group_id == test_group.id
    assert result.duration_minutes == 90


# Проверка поиска занятий конкретной группы
def test_find_lessons_by_group(db_session, test_group):

    repository = LessonRepository(db_session)

    lesson = Lesson(
        topic="Speaking Practice",
        start_time=datetime.now() + timedelta(days=1),
        duration_minutes=90,
        status=LessonStatus.SCHEDULED,
        group_id=test_group.id
    )

    repository.save(lesson)

    lessons = repository.find_by_group_id(test_group.id)

    assert any(item.id == lesson.id for item in lessons)

    assert all(
        item.group_id == test_group.id
        for item in lessons
    )