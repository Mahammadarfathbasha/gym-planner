from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_POST

from .models import Task


def task_list(request):
    tasks = Task.objects.order_by("completed", "due_at", "-created_at")
    completed_count = tasks.filter(completed=True).count()
    return render(
        request,
        "tasks/task_list.html",
        {
            "tasks": tasks,
            "completed_count": completed_count,
            "pending_count": tasks.count() - completed_count,
        },
    )


@require_POST
def create_task(request):
    title = request.POST.get("title", "").strip()
    description = request.POST.get("description", "").strip()
    diary_note = request.POST.get("diary_note", "").strip()
    due_at = parse_datetime(request.POST.get("due_at", "").strip())
    if due_at and timezone.is_naive(due_at):
        due_at = timezone.make_aware(due_at)
    priority = request.POST.get("priority", Task.Priority.MEDIUM)
    if priority not in Task.Priority.values:
        priority = Task.Priority.MEDIUM

    if title:
        Task.objects.create(
            title=title,
            description=description,
            diary_note=diary_note,
            due_at=due_at,
            priority=priority,
        )

    return redirect("task_list")


@require_POST
def toggle_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.completed = not task.completed
    task.completed_at = timezone.now() if task.completed else None
    task.save(update_fields=["completed", "completed_at"])
    return redirect("task_list")


@require_POST
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.delete()
    return redirect("task_list")