from rest_framework import serializers

from .models import Experiment
from .services import (
    validate_dataset,
    validate_dependencies,
    validate_python_version,
    validate_script,
)


class ExperimentSerializer(serializers.ModelSerializer):
    owner = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Experiment
        fields = [
            "id",
            "name",
            "description",
            "owner",
            "script",
            "dataset",
            "configuration",
            "python_version",
            "dependencies",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "status", "created_at", "updated_at"]

    def validate_script(self, value):
        validate_script(value)
        return value

    def validate_dataset(self, value):
        validate_dataset(value)
        return value

    def validate_python_version(self, value):
        validate_python_version(value)
        return value

    def validate_dependencies(self, value):
        validate_dependencies(value)
        return value

    def validate_configuration(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("Configuration must be a JSON object.")
        return value
