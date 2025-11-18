import pytest
import json
from django.urls import reverse
from task_crud import db


pytestmark = pytest.mark.django_db

@pytest.mark.parametrize("endpoint", [
    reverse('api_task_list_create'),
])
def test_api_list_empty(client, endpoint):
    response = client.get(endpoint)
    assert response.status_code == 200
    assert response.json() == []

def test_api_create_task_success(client, sample_task_data):
    url = reverse('api_task_list_create')
    response = client.post(url, json.dumps(sample_task_data), content_type='application/json')
    
    assert response.status_code == 201
    data = response.json()
    assert 'id' in data
    assert data['title'] == sample_task_data['title']
    assert data['status'] == sample_task_data['status']
    
    
    task_in_db = db.get_task(data['id'])
    assert task_in_db is not None
    assert task_in_db['title'] == sample_task_data['title']

@pytest.mark.parametrize("invalid_data, expected_error_field", [
        ({"title": ""}, "title"), 
        ({"title": "Valid", "due_date": "2025-99-99"}, "due_date"),
        ({"title": "Valid", "status": "Invalid Status"}, "status"),
    ])
def test_api_create_task_validation_failure(client, invalid_data, expected_error_field):
    """Test task creation with invalid data."""
    url = reverse('api_task_list_create')
    valid_data = {"title": "Valid Task", "description": "Desc", "due_date": "2025-12-31", "status": "To Do"}
    valid_data.update(invalid_data)
    
    response = client.post(url, json.dumps(valid_data), content_type='application/json')
    
    assert response.status_code == 400
    data = response.json()
    assert 'error' in data
    assert expected_error_field in data['details']

def test_api_retrieve_task_success(client, create_task_fixture):
    """Test retrieving a single task."""
    task_id = create_task_fixture(title="Retrieve Me")
    url = reverse('api_task_detail', args=[task_id])
    response = client.get(url)
    
    assert response.status_code == 200
    data = response.json()
    assert data['id'] == task_id
    assert data['title'] == "Retrieve Me"

def test_api_retrieve_task_not_found(client):
    """Test retrieving a non-existent task."""
    url = reverse('api_task_detail', args=[9999])
    response = client.get(url)
    assert response.status_code == 404

def test_api_update_task_success(client, create_task_fixture):
    """Test successful update of an existing task."""
    task_id = create_task_fixture(title="Old Title", status="To Do")
    url = reverse('api_task_detail', args=[task_id])
    
    updated_data = {
        "title": "New Title",
        "description": "Updated description",
        "due_date": "2026-01-01",
        "status": "Done"
    }
    
    response = client.put(url, json.dumps(updated_data), content_type='application/json')
    
    assert response.status_code == 200
    data = response.json()
    assert data['title'] == "New Title"
    assert data['status'] == "Done"
    
    
    task_in_db = db.get_task(task_id)
    assert task_in_db['title'] == "New Title"
    assert task_in_db['status'] == "Done"

def test_api_delete_task_success(client, create_task_fixture):
    task_id = create_task_fixture(title="Delete Me")
    url = reverse('api_task_detail', args=[task_id])
    
    response = client.delete(url)
    assert response.status_code == 204
    
    
    task_in_db = db.get_task(task_id)
    assert task_in_db is None

def test_api_delete_task_not_found(client):
    url = reverse('api_task_detail', args=[9999])
    response = client.delete(url)
    assert response.status_code == 404
