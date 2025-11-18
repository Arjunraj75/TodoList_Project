import json
import logging
from datetime import datetime
from Notification.email_notification import EmailNotification
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseNotFound, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from . import db


logger = logging.getLogger('task_crud')



def json_response(data, status=200):
    return JsonResponse(data, status=status, safe=False)

def validate_task_data(data, is_update=False):
    errors = {}
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    due_date_str = data.get('due_date', '').strip()
    status = data.get('status', 'To Do').strip()

    if not title:
        errors['title'] = 'Title is required.'
    
    if due_date_str:
        try:
            
            datetime.strptime(due_date_str, '%Y-%m-%d')
        except ValueError:
            errors['due_date'] = 'Invalid date format. Use YYYY-MM-DD.'
    
    valid_statuses = ['To Do', 'In Progress', 'Done']
    if status not in valid_statuses:
        errors['status'] = f'Invalid status. Must be one of: {", ".join(valid_statuses)}.'

    return {
        'title': title,
        'description': description,
        'due_date': due_date_str if due_date_str else None,
        'status': status
    }, errors



@csrf_exempt
@require_http_methods(["GET", "POST"])
def task_api_list_create(request):
    if request.method == 'GET':
        try:
            tasks = db.get_all_tasks()
            logger.info("API: Successfully retrieved all tasks.")
            return json_response(tasks)
        except Exception as e:
            logger.error(f"API GET /tasks failed: {e}")
            return json_response({'Internal server error while fetching tasks.'}, status=500)

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            logger.warning("tasks received invalid JSON.")
            return json_response({'error': 'Invalid JSON format.'}, status=400)

        validated_data, errors = validate_task_data(data)
        if errors:
            logger.warning(f"tasks validation failed: {errors}")
            return json_response({'error': 'Validation failed', 'details': errors}, status=400)

        try:
            task_id = db.create_task(**validated_data)
            if task_id:
                new_task = db.get_task(task_id)
                logger.info(f"Task created successfully with ID: {task_id}")
                return json_response(new_task, status=201)
            else:
                logger.error("tasks failed to create task in DB.")
                return json_response({'error': 'Failed to create task in database.'}, status=500)
        except Exception as e:
            logger.error(f"failed during database operation: {e}")
            return json_response({'error': 'Internal server error during task creation.'}, status=500)

@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def task_api_detail(request, task_id):
    task = db.get_task(task_id)
    if not task:
        logger.warning(f"Task with ID {task_id} not found.")
        return json_response({'error': f'Task with ID {task_id} not found.'}, status=404)

    if request.method == 'GET':
        logger.info(f"Retrieved task with ID: {task_id}")
        return json_response(task)

    elif request.method == 'PUT':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            logger.warning(f"tasks/{task_id} received invalid JSON.")
            return json_response({'error': 'Invalid JSON format.'}, status=400)

        validated_data, errors = validate_task_data(data, is_update=True)
        if errors:
            logger.warning(f"tasks/{task_id} validation failed: {errors}")
            return json_response({'error': 'Validation failed', 'details': errors}, status=400)

        try:
            success = db.update_task(task_id, **validated_data)
            if success:
                updated_task = db.get_task(task_id)
                logger.info(f"Task with ID {task_id} updated successfully.")
                return json_response(updated_task)
            else:
                logger.error(f"tasks/{task_id} failed to update task in DB.")
                return json_response({'error': 'Failed to update task in database.'}, status=500)
        except Exception as e:
            logger.error(f"tasks/{task_id} failed during DB operation: {e}")
            return json_response({'error': 'Internal server error during task update.'}, status=500)

    elif request.method == 'DELETE':
        try:
            success = db.delete_task(task_id)
            if success:
                logger.info(f"Task with ID {task_id} deleted successfully.")
                return HttpResponse(status=204)
            else:
                logger.error(f"tasks/{task_id} failed to delete task in DB.")
                return json_response({'error': 'Failed to delete task in database.'}, status=500)
        except Exception as e:
            logger.error(f"tasks/{task_id} failed during DB operation: {e}")
            return json_response({'error': 'Internal server error during task deletion.'}, status=500)



def task_list_view(request):
    try:
        tasks = db.get_all_tasks()
        logger.info("Displaying task list.")
        return render(request, 'task_crud/task_list.html', {'tasks': tasks})
    except Exception as e:
        logger.error(f"Web task_list_view failed: {e}")
        return render(request, 'task_crud/error.html', {'error_message': 'Could not load tasks.'}, status=500)

def task_add_view(request):
    if request.method == 'POST':
        data = request.POST.dict()
        logger.info(f"this is the data comes form the request...{data}")
        validated_data, errors = validate_task_data(data)

        if errors:

            notification_response = EmailNotification().send_notification_error(error=errors)
            logger.info(f"Notification response to add the task in the view..{notification_response}")
            logger.warning(f"task_add_view validation failed: {errors}")
            return render(request, 'task_crud/task_form.html', {
                'errors': errors,
                'task': data,
                'form_title': 'Add New Task'
            }, status=400)

        try:
            task_id = db.create_task(**validated_data)
            if task_id:
                notification_response = EmailNotification().send_notification(request=data)
                logger.info(f"Task added successfully with ID: {task_id}")
                return redirect('task_list')
            else:
                logger.error("Web task_add_view failed to create task in DB.")
                return render(request, 'task_crud/error.html', {'error_message': 'Failed to save task.'}, status=500)
        except Exception as e:
            logger.error(f"Web task_add_view failed during DB operation: {e}")
            return render(request, 'task_crud/error.html', {'error_message': 'An unexpected error occurred while adding the task.'}, status=500)

    
    logger.info("Web: Displaying add task form.")
    return render(request, 'task_crud/task_form.html', {'form_title': 'Add New Task'})

def task_edit_view(request, task_id):
    task = db.get_task(task_id)
    if not task:
        logger.warning(f"Task with ID {task_id} not found for editing.")
        return HttpResponseNotFound("Task not found")

    if request.method == 'POST':
        data = request.POST.dict()
        validated_data, errors = validate_task_data(data, is_update=True)

        if errors:
            logger.warning(f"Web task_edit_view validation failed for ID {task_id}: {errors}")
            
            task.update(data)
            return render(request, 'task_crud/task_form.html', {
                'errors': errors,
                'task': task,
                'form_title': 'Edit Task'
            }, status=400)

        try:
            success = db.update_task(task_id, **validated_data)
            if success:
                logger.info(f"Task with ID {task_id} updated successfully.")
                return redirect('task_list')
            else:
                logger.error(f"task_edit_view failed to update task ID {task_id} in DB.")
                return render(request, 'task_crud/error.html', {'error_message': 'Failed to update task.'}, status=500)
        except Exception as e:
            logger.error(f"Web task_edit_view failed during DB operation for ID {task_id}: {e}")
            return render(request, 'task_crud/error.html', {'error_message': 'An unexpected error occurred while updating the task.'}, status=500)

    
    logger.info(f"Web: Displaying edit task form for ID: {task_id}")
    return render(request, 'task_crud/task_form.html', {
        'task': task,
        'form_title': 'Edit Task'
    })

@require_http_methods(["POST"])
def task_delete_view(request, task_id):
    task = db.get_task(task_id)
    if not task:
        logger.warning(f"Task with ID {task_id} not found for deletion.")
        return HttpResponseNotFound("Task not found")

    try:
        success = db.delete_task(task_id)
        if success:
            logger.info(f"Task with ID {task_id} deleted successfully.")
            return redirect('task_list')
        else:
            logger.error(f"Web task_delete_view failed to delete task ID {task_id} in DB.")
            return render(request, 'task_crud/error.html', {'error_message': 'Failed to delete task.'}, status=500)
    except Exception as e:
        logger.error(f"Web task_delete_view failed during DB operation for ID {task_id}: {e}")
        return render(request, 'task_crud/error.html', {'error_message': 'An unexpected error occurred while deleting the task.'}, status=500)
