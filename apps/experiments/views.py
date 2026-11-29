from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Experiment
from .serializers import ExperimentSerializer


class ExperimentViewSet(viewsets.ModelViewSet):
    serializer_class = ExperimentSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return Experiment.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        experiment = serializer.save(owner=self.request.user)
        experiment.status = Experiment.Status.REGISTERED
        experiment.save(update_fields=["status", "updated_at"])


@login_required
def experiment_list(request):
    experiments = Experiment.objects.filter(owner=request.user)
    return render(request, "experiments/list.html", {"experiments": experiments})


@login_required
def experiment_detail(request, pk):
    experiment = get_object_or_404(Experiment, pk=pk, owner=request.user)
    return render(request, "experiments/detail.html", {"experiment": experiment})
