from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Comment, Document, Notification, Task, TimelineEvent


@receiver(post_save, sender=Task)
def task_timeline(sender, instance, created, **kwargs):
    verb = "created task" if created else "updated task"
    TimelineEvent.objects.create(
        project=instance.project,
        actor=instance.assigned_to or instance.project.owner,
        verb=verb,
        description=instance.title if hasattr(instance, "title") else getattr(instance, "name", ""),
        task=instance,
    )


@receiver(post_save, sender=Document)
def document_timeline(sender, instance, created, **kwargs):
    verb = "uploaded document" if created else "updated document"
    TimelineEvent.objects.create(
        project=instance.project,
        actor=instance.uploaded_by,
        verb=verb,
        description=instance.name or instance.file.name,
        document=instance,
    )


@receiver(post_save, sender=Comment)
def comment_timeline_and_notifications(sender, instance, created, **kwargs):
    if created:
        TimelineEvent.objects.create(
            project=instance.project or instance.task.project,
            actor=instance.author,
            verb="commented",
            description=instance.content[:200],
            comment=instance,
            task=instance.task,
        )

        recipients = set()
        proj = instance.project or (instance.task.project if instance.task else None)
        if proj:
            recipients.add(proj.owner)
        if instance.task and instance.task.assigned_to:
            recipients.add(instance.task.assigned_to)

        recipients = [u for u in recipients if u and u != instance.author]
        for r in recipients:
            Notification.objects.create(
                recipient=r,
                actor=instance.author,
                project=proj,
                verb="commented on",
                description=instance.content[:200],
                url=f"/projects/{proj.id}/" + (f"tasks/{instance.task.id}/" if instance.task else ""),
            )
