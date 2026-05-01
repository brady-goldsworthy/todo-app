import json

from django.test import TestCase

from .models import Todo


class TodoApiTests(TestCase):
    def test_create_and_list_todo(self):
        create_response = self.client.post(
            "/api/todos/",
            data=json.dumps({"title": "Buy milk"}),
            content_type="application/json",
        )
        self.assertEqual(create_response.status_code, 201)
        self.assertEqual(create_response.json()["title"], "Buy milk")
        self.assertFalse(create_response.json()["completed"])

        list_response = self.client.get("/api/todos/")
        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(len(list_response.json()), 1)

    def test_update_todo(self):
        todo = Todo.objects.create(title="Old title")
        response = self.client.patch(
            f"/api/todos/{todo.id}/",
            data=json.dumps({"title": "New title", "completed": True}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        todo.refresh_from_db()
        self.assertEqual(todo.title, "New title")
        self.assertTrue(todo.completed)

    def test_delete_todo(self):
        todo = Todo.objects.create(title="Will delete")
        response = self.client.delete(f"/api/todos/{todo.id}/")

        self.assertEqual(response.status_code, 204)
        self.assertEqual(Todo.objects.count(), 0)
