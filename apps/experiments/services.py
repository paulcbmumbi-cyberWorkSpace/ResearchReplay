import re
from pathlib import Path

from django.conf import settings
from rest_framework.exceptions import ValidationError


SCRIPT_EXTENSIONS = {".py"}
DATASET_EXTENSIONS = {".csv", ".tsv", ".json", ".parquet", ".npy", ".npz", ".h5"}
DEPENDENCY_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*(?:[<>=!~]{1,2}[A-Za-z0-9.*_-]+)?$")
PYTHON_VERSION_PATTERN = re.compile(r"^3\.(?:[0-9]|[1-9][0-9])(?:\.[0-9]+)?$")


def validate_script(upload):
    if not upload:
        raise ValidationError({"script": "A Python script is required."})
    if Path(upload.name).suffix.lower() not in SCRIPT_EXTENSIONS:
        raise ValidationError({"script": "Only .py scripts are accepted."})
    if upload.size > settings.EXPERIMENT_SCRIPT_MAX_BYTES:
        raise ValidationError({"script": "The script exceeds the configured size limit."})
    try:
        content = upload.read()
        upload.seek(0)
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValidationError({"script": "The script must be UTF-8 text."}) from exc
    if "\x00" in text:
        raise ValidationError({"script": "Null bytes are not allowed in Python scripts."})


def validate_dataset(upload):
    if not upload:
        raise ValidationError({"dataset": "A research dataset is required."})
    if Path(upload.name).suffix.lower() not in DATASET_EXTENSIONS:
        raise ValidationError({
            "dataset": "Allowed dataset formats: CSV, TSV, JSON, Parquet, NPY, NPZ, or H5."
        })
    if upload.size > settings.EXPERIMENT_DATASET_MAX_BYTES:
        raise ValidationError({"dataset": "The dataset exceeds the configured size limit."})


def validate_python_version(version):
    if not PYTHON_VERSION_PATTERN.fullmatch(version):
        raise ValidationError({
            "python_version": "Use a Python 3 version such as 3.11 or 3.11.9."
        })


def validate_dependencies(dependencies):
    for line in dependencies.splitlines():
        requirement = line.strip()
        if not requirement or requirement.startswith("#"):
            continue
        if ";" in requirement or " " in requirement:
            raise ValidationError({
                "dependencies": "Use one package requirement per line without markers or shell syntax."
            })
        if not DEPENDENCY_PATTERN.fullmatch(requirement):
            raise ValidationError({
                "dependencies": f"Invalid package requirement: {requirement}"
            })
