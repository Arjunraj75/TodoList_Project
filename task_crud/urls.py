from django.urls import path
from . import views

urlpatterns = [
    path('', views.task_list_view, name='task_list'),
    path('add/', views.task_add_view, name='task_add'),
    path('edit/<int:task_id>/', views.task_edit_view, name='task_edit'),
    path('delete/<int:task_id>/', views.task_delete_view, name='task_delete'),
    path('api/tasks/', views.task_api_list_create, name='api_task_list_create'),
    path('api/tasks/<int:task_id>/', views.task_api_detail, name='api_task_detail'),
]
