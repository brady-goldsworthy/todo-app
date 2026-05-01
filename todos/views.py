import json

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Todo


def serialize_todo(todo):
    return {
        "id": todo.id,
        "title": todo.title,
        "completed": todo.completed,
        "created_at": todo.created_at.isoformat(),
        "updated_at": todo.updated_at.isoformat(),
    }


def parse_json_body(request):
    if not request.body:
        return {}

    try:
        return json.loads(request.body)
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON body.")


def parse_completed(value):
    if isinstance(value, bool):
        return value

    raise ValueError("'completed' must be a boolean.")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def todo_collection(request):
    if request.method == "GET":
        todos = Todo.objects.order_by("-created_at")
        return JsonResponse([serialize_todo(todo) for todo in todos], safe=False)

    try:
        data = parse_json_body(request)
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)

    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return JsonResponse({"error": "'title' is required and must be a non-empty string."}, status=400)

    completed = data.get("completed", False)
    try:
        completed = parse_completed(completed)
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)

    todo = Todo.objects.create(title=title.strip(), completed=completed)
    return JsonResponse(serialize_todo(todo), status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def todo_detail(request, todo_id):
    try:
        todo = Todo.objects.get(pk=todo_id)
    except Todo.DoesNotExist:
        return JsonResponse({"error": "Todo not found."}, status=404)

    if request.method == "GET":
        return JsonResponse(serialize_todo(todo))

    if request.method == "DELETE":
        todo.delete()
        return HttpResponse(status=204)

    try:
        data = parse_json_body(request)
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)

    updated_fields = []

    if "title" in data:
        title = data["title"]
        if not isinstance(title, str) or not title.strip():
            return JsonResponse({"error": "'title' must be a non-empty string."}, status=400)
        todo.title = title.strip()
        updated_fields.append("title")

    if "completed" in data:
        try:
            todo.completed = parse_completed(data["completed"])
        except ValueError as error:
            return JsonResponse({"error": str(error)}, status=400)
        updated_fields.append("completed")

    if not updated_fields:
        return JsonResponse({"error": "Provide at least one of 'title' or 'completed' to update."}, status=400)

    todo.save(update_fields=updated_fields + ["updated_at"])
    return JsonResponse(serialize_todo(todo))
