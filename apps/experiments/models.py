from django.db import models
from django.conf import settings


def script_upload_path(instance, filename):
    return f"experiments/{instance.owner_id}/{instance.pk or 'pending'}/scripts/{filename}"


def dataset_upload_path(instance, filename):
    return f"experiments/{instance.owner_id}/{instance.pk or 'pending'}/datasets/{filename}"


class Experiment(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        REGISTERED = "registered", "Registered"
        READY = "ready", "Ready"

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="experiments",
    )
    script = models.FileField(upload_to=script_upload_path)
    dataset = models.FileField(upload_to=dataset_upload_path)
    configuration = models.JSONField(default=dict, blank=True)
    python_version = models.CharField(max_length=20, default="3.11")
    dependencies = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name
