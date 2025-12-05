from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


class User(AbstractUser):
    is_manager = models.BooleanField(default=False)


class Project(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, related_name="projects", on_delete=models.CASCADE)
    members = models.ManyToManyField(User, related_name="joined_projects", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Task(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    project = models.ForeignKey(Project, related_name="tasks", on_delete=models.CASCADE)
    assigned_to = models.ForeignKey(User, related_name="tasks", on_delete=models.SET_NULL, null=True, blank=True)
    completed = models.BooleanField(default=False)
    due_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Document(models.Model):
    project = models.ForeignKey("Project", related_name="documents", on_delete=models.CASCADE)
    uploaded_by = models.ForeignKey(User, related_name="uploaded_documents", on_delete=models.SET_NULL, null=True)
    file = models.FileField(upload_to="documents/%Y/%m/%d/")
    name = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name or self.file.name


class Comment(models.Model):
    project = models.ForeignKey(
        "Project",
        related_name="comments",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    task = models.ForeignKey("Task", related_name="comments", on_delete=models.CASCADE, null=True, blank=True)
    author = models.ForeignKey(User, related_name="comments", on_delete=models.SET_NULL, null=True)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if not self.project and not self.task:
            raise ValidationError("Comment must be linked to a project or a task.")

    def __str__(self):
        return f"Comment by {self.author} on {self.project or self.task}"


class TimelineEvent(models.Model):
    project = models.ForeignKey("Project", related_name="timeline_events", on_delete=models.CASCADE)
    actor = models.ForeignKey(User, related_name="timeline_actions", on_delete=models.SET_NULL, null=True)
    verb = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    task = models.ForeignKey("Task", null=True, blank=True, related_name="+", on_delete=models.CASCADE)
    comment = models.ForeignKey("Comment", null=True, blank=True, related_name="+", on_delete=models.CASCADE)
    document = models.ForeignKey("Document", null=True, blank=True, related_name="+", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.project} — {self.verb} by {self.actor}"


class Notification(models.Model):
    recipient = models.ForeignKey(User, related_name="notifications", on_delete=models.CASCADE)
    actor = models.ForeignKey(User, null=True, blank=True, related_name="sent_notifications", on_delete=models.SET_NULL)
    project = models.ForeignKey(
        "Project", null=True, blank=True, related_name="notifications", on_delete=models.CASCADE
    )
    verb = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    url = models.CharField(max_length=512, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def mark_read(self):
        self.read = True
        self.save(update_fields=["read"])
