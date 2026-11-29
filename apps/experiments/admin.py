from django.contrib import admin
from .models import Experiment


@admin.register(Experiment)
class ExperimentAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "status", "python_version", "created_at"]
    list_filter = ["status", "python_version", "created_at"]
    search_fields = ["name", "description", "owner__username"]
    readonly_fields = ["created_at", "updated_at"]
