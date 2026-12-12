from sqlalchemy import text, inspect


# Проверка подключения к PostgreSQL
def test_database_connection(db_session):

    result = db_session.execute(
        text("SELECT 1")
    ).scalar_one()

    assert result == 1


# Проверка имени базы данных
def test_database_name(db_session):

    result = db_session.execute(
        text("SELECT current_database()")
    ).scalar_one()

    assert result == "english_school_test_db"


# Проверка создания всех таблиц
def test_database_tables(test_engine):

    inspector = inspect(test_engine)

    tables = set(
        inspector.get_table_names()
    )

    expected_tables = {
        "students",
        "teachers",
        "groups",
        "subscriptions",
        "lessons",
        "revoked_tokens"
    }

    assert expected_tables.issubset(tables)