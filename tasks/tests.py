from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Task


class TaskViewTests(TestCase):
    def test_task_list_renders_existing_tasks(self):
        Task.objects.create(title="Write report")

        response = self.client.get(reverse("task_list"))

        self.assertContains(response, "Write report")
        self.assertContains(response, "Complete workout")
        self.assertContains(response, "To-Do Planner")
        self.assertContains(response, "Gym Planner")
        self.assertContains(response, "Dino Dash")
        self.assertContains(response, "mode-transition")
        self.assertContains(response, "transition-close")
        self.assertContains(response, "@arfathbashaK@gmail.com")
        self.assertContains(response, "Welcome to your fitness journey!")
        self.assertContains(response, "Plan your")
        self.assertContains(response, "Thank you for showing up for your workout.")
        self.assertTemplateUsed(response, "tasks/task_list.html")

    def test_create_task(self):
        due_at = timezone.now() + timedelta(days=2)
        response = self.client.post(
            reverse("create_task"),
            {
                "title": "Plan sprint",
                "description": "Prepare the backlog",
                "diary_note": "I feel ready to organize the week.",
                "due_at": due_at.isoformat(),
                "priority": Task.Priority.HIGH,
            },
        )

        self.assertRedirects(response, reverse("task_list"))
        task = Task.objects.get()
        self.assertEqual(task.title, "Plan sprint")
        self.assertEqual(task.description, "Prepare the backlog")
        self.assertEqual(task.diary_note, "I feel ready to organize the week.")
        self.assertEqual(task.priority, Task.Priority.HIGH)
        self.assertIsNotNone(task.due_at)

    def test_create_task_requires_title(self):
        response = self.client.post(reverse("create_task"), {"title": "   "})

        self.assertRedirects(response, reverse("task_list"))
        self.assertFalse(Task.objects.exists())

    def test_toggle_task(self):
        task = Task.objects.create(title="Review code")

        response = self.client.post(reverse("toggle_task", args=[task.id]))

        self.assertRedirects(response, reverse("task_list"))
        task.refresh_from_db()
        self.assertTrue(task.completed)
        self.assertIsNotNone(task.completed_at)

        self.client.post(reverse("toggle_task", args=[task.id]))
        task.refresh_from_db()
        self.assertFalse(task.completed)
        self.assertIsNone(task.completed_at)

    def test_delete_task(self):
        task = Task.objects.create(title="Remove this task")

        response = self.client.post(reverse("delete_task", args=[task.id]))

        self.assertRedirects(response, reverse("task_list"))
        self.assertFalse(Task.objects.filter(id=task.id).exists())
