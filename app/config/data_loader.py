from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select

from app.config.database import SessionLocal

from app.entity import (
    Teacher,
    Group,
    Student,
    Subscription,
    SubscriptionStatus,
    Lesson,
    LessonStatus
)


def get_or_create(db, model, filters, values):

    obj = db.scalar(
        select(model).filter_by(**filters)
    )

    if obj is None:
        obj = model(**filters, **values)
        db.add(obj)
        db.flush()

    return obj


def load_data():

    with SessionLocal() as db:

        try:

            # 1. Создание преподавателей

            teachers = {}

            teachers_data = [
                ("Анна", "Иванова", "anna@example.com", 5),
                ("Елена", "Соколова", "elena@example.com", 8),
                ("Михаил", "Кузнецов", "mikhail@example.com", 3)
            ]

            for first, last, email, experience in teachers_data:

                teachers[email] = get_or_create(
                    db,
                    Teacher,
                    {"email": email},
                    {
                        "first_name": first,
                        "last_name": last,
                        "qualification": "English teacher",
                        "experience_years": experience
                    }
                )

            # 2. Создание учебных групп

            groups = {}

            groups_data = [
                ("English A2", "A2", "GROUP", 8,
                 "101", "anna@example.com"),

                ("English B1", "B1", "GROUP", 8,
                 "102", "elena@example.com"),

                ("Individual B2", "B2", "INDIVIDUAL", 1,
                 "103", "mikhail@example.com")
            ]

            for name, level, kind, size, room, email in groups_data:

                groups[level] = get_or_create(
                    db,
                    Group,
                    {"name": name},
                    {
                        "english_level": level,
                        "lesson_type": kind,
                        "max_students": size,
                        "classroom": room,
                        "teacher_id": teachers[email].id
                    }
                )

            # 3. Создание учеников

            students = {}

            students_data = [
                ("Мария", "Петрова", "maria@example.com", "A2"),
                ("Александр", "Смирнов", "alex@example.com", "A2"),
                ("Ольга", "Волкова", "olga@example.com", "B1"),
                ("Дмитрий", "Орлов", "dmitry@example.com", "B1"),
                ("Алина", "Морозова", "alina@example.com", "B1"),
                ("Артём", "Попов", "artem@example.com", "B2")
            ]

            for first, last, email, level in students_data:

                students[email] = get_or_create(
                    db,
                    Student,
                    {"email": email},
                    {
                        "first_name": first,
                        "last_name": last,
                        "english_level": level,
                        "password": "DISABLED_TEST_ACCOUNT",
                        "role": "STUDENT",
                        "group_id": groups[level].id
                    }
                )

            # 4. Создание абонементов

            subscriptions_data = [
                ("maria@example.com", 8, 8),
                ("alex@example.com", 8, 5),
                ("olga@example.com", 8, 7),
                ("dmitry@example.com", 8, 1),
                ("alina@example.com", 8, 0),
                ("artem@example.com", 4, 2)
            ]

            for email, total, remaining in subscriptions_data:

                student = students[email]

                if student.role != "STUDENT":
                    continue

                existing = db.scalar(
                    select(Subscription)
                    .where(Subscription.student_id == student.id)
                    .limit(1)
                )

                if existing is None:

                    status = (
                        SubscriptionStatus.COMPLETED
                        if remaining == 0
                        else SubscriptionStatus.ACTIVE
                    )

                    subscription = Subscription(
                        name=f"Абонемент на {total} занятий",
                        price=Decimal(total * 1000),
                        total_lessons=total,
                        remaining_lessons=remaining,
                        start_date=date.today(),
                        end_date=date.today() + timedelta(days=30),
                        status=status,
                        student_id=student.id
                    )

                    db.add(subscription)

            # 5. Создание расписания занятий

            lessons_data = [
                ("English Grammar", "A2", 1),
                ("Speaking Practice", "A2", 3),
                ("Business English", "B1", 1),
                ("Vocabulary Practice", "B1", 4),
                ("Advanced Grammar", "B2", 2),
                ("Conversation Practice", "B2", 5)
            ]

            for topic, level, days in lessons_data:

                start_time = (
                    datetime.now() + timedelta(days=days)
                ).replace(
                    hour=17,
                    minute=0,
                    second=0,
                    microsecond=0
                )

                get_or_create(
                    db,
                    Lesson,
                    {
                        "topic": topic,
                        "group_id": groups[level].id
                    },
                    {
                        "start_time": start_time,
                        "duration_minutes": 90,
                        "status": LessonStatus.SCHEDULED
                    }
                )

            db.commit()

            print("Преподаватели — OK")
            print("Учебные группы — OK")
            print("Ученики — OK")
            print("Абонементы — OK")
            print("Расписание — OK")
            print("Загрузка данных успешно завершена!")

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    load_data()