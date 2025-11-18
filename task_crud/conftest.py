import pytest
import os
import sqlite3
import tempfile
from django.test import Client
from task_crud import db

@pytest.fixture(scope='session', autouse=True)
def setup_test_database():
    temp_db_file = tempfile.NamedTemporaryFile(delete=False)
    temp_db_path = temp_db_file.name
    temp_db_file.close()
    original_db_name = db.DATABASE_NAME
    db.DATABASE_NAME = temp_db_path
    db.init_db()
    yield
    db.DATABASE_NAME = original_db_name
    os.remove(temp_db_path)

@pytest.fixture
def client():
    return Client()

@pytest.fixture(autouse=True)
def clean_db_before_each_test():
    conn = db.get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks")
    conn.commit()
    conn.close()

@pytest.fixture
def create_task_fixture():
    def _create_task(title="Test Task", description="Test Description", due_date="2025-12-31", status="To Do"):
        task_id = db.create_task(title, description, due_date, status)
        return task_id
    return _create_task

@pytest.fixture
def sample_task_data():
    return {
        "title": "Buy groceries",
        "description": "Milk, eggs, bread, and cheese.",
        "due_date": "2025-11-20",
        "status": "To Do"
    }
