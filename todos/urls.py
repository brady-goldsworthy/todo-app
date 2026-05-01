from django.urls import path

from . import views

urlpatterns = [
    path("todos/", views.todo_collection, name="todo-collection"),
    path("todos/<int:todo_id>/", views.todo_detail, name="todo-detail"),
]
