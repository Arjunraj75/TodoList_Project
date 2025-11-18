import pytest
from django.urls import reverse
from task_crud import db

pytestmark = pytest.mark.django_db

def test_task_list_view_empty(client):
    response = client.get(reverse('task_list'))
    assert response.status_code == 200
    assert 'No Tasks Found!' in response.content.decode()

def test_task_list_view_with_tasks(client, create_task_fixture):
    create_task_fixture(title="Task One")
    create_task_fixture(title="Task Two")
    
    response = client.get(reverse('task_list'))
    assert response.status_code == 200
    content = response.content.decode()
    assert 'Task One' in content
    assert 'Task Two' in content
    assert 'No Tasks Found!' not in content

def test_task_add_view_get(client):
    response = client.get(reverse('task_add'))
    assert response.status_code == 200
    assert 'Add New Task' in response.content.decode()

def test_task_add_view_post_success(client):
    task_data = {
        'title': 'New Task via Web',
        'description': 'Description for web task',
        'due_date': '2025-12-25',
        'status': 'To Do',
        'csrfmiddlewaretoken': 'dummy' 
    }
    response = client.post(reverse('task_add'), task_data, follow=True)
    
    
    assert response.status_code == 200
    assert response.redirect_chain[0][0] == reverse('task_list')
    
    
    tasks = db.get_all_tasks()
    assert len(tasks) == 1
    assert tasks[0]['title'] == 'New Task via Web'

def test_task_add_view_post_validation_failure(client):
    """Test POST request with invalid data."""
    task_data = {
        'title': '', 
        'description': 'Description',
        'due_date': '2025-12-25',
        'status': 'To Do',
        'csrfmiddlewaretoken': 'dummy'
    }
    response = client.post(reverse('task_add'), task_data)
    
    assert response.status_code == 400 
    content = response.content.decode()
    assert 'Title: Title is required.' in content
    assert 'Add New Task' in content
    
    
    assert len(db.get_all_tasks()) == 0

def test_task_edit_view_get(client, create_task_fixture):
    """Test the GET request for the edit task form."""
    task_id = create_task_fixture(title="Task to Edit")
    response = client.get(reverse('task_edit', args=[task_id]))
    assert response.status_code == 200
    content = response.content.decode()
    assert 'Edit Task' in content
    assert 'Task to Edit' in content

def test_task_edit_view_post_success(client, create_task_fixture):
    """Test successful POST request to edit an existing task."""
    task_id = create_task_fixture(title="Original Title", status="To Do")
    
    updated_data = {
        'title': 'Updated Title',
        'description': 'New Description',
        'due_date': '2026-01-01',
        'status': 'Done',
        'csrfmiddlewaretoken': 'dummy'
    }
    response = client.post(reverse('task_edit', args=[task_id]), updated_data, follow=True)
    
    
    assert response.status_code == 200
    assert response.redirect_chain[0][0] == reverse('task_list')
    
    
    task = db.get_task(task_id)
    assert task['title'] == 'Updated Title'
    assert task['status'] == 'Done'

def test_task_delete_view_post_success(client, create_task_fixture):
    """Test successful POST request to delete a task."""
    task_id = create_task_fixture(title="Task to Delete")
    
    response = client.post(reverse('task_delete', args=[task_id]), {'csrfmiddlewaretoken': 'dummy'}, follow=True)
    
    
    assert response.status_code == 200
    assert response.redirect_chain[0][0] == reverse('task_list')
    
    
    assert db.get_task(task_id) is None

def test_task_delete_view_not_found(client):
    """Test POST request to delete a non-existent task."""
    response = client.post(reverse('task_delete', args=[9999]), {'csrfmiddlewaretoken': 'dummy'})
    assert response.status_code == 404
