from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView,
)

from .forms import IncidentForm
from .models import Incident
from .permissions import is_administrator


class HomeView(TemplateView):
    """Public CV landing page. No private data is shown here."""
    template_name = "home.html"


class RoleScopedIncidentsMixin(LoginRequiredMixin):
    """Administrators see every incident; other users only their own.

    Used by list, detail and edit: an incident outside the scope gives a 404.
    """

    def get_queryset(self):
        queryset = Incident.objects.select_related("created_by")
        if is_administrator(self.request.user):
            return queryset
        return queryset.filter(created_by=self.request.user)


class IncidentListView(RoleScopedIncidentsMixin, ListView):
    model = Incident
    template_name = "incidents/list.html"
    context_object_name = "incidents"
    paginate_by = 10


class IncidentDetailView(RoleScopedIncidentsMixin, DetailView):
    model = Incident
    template_name = "incidents/detail.html"
    context_object_name = "incident"


class IncidentCreateView(LoginRequiredMixin, CreateView):
    model = Incident
    form_class = IncidentForm
    template_name = "incidents/form.html"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Your incident has been recorded.")
        return response

    def get_success_url(self):
        return reverse("incidents:detail", kwargs={"pk": self.object.pk})


class IncidentUpdateView(RoleScopedIncidentsMixin, UpdateView):
    """Owner edits their own incident; an administrator edits any incident.

    The form only has title and description, so the owner can never change.
    """
    model = Incident
    form_class = IncidentForm
    template_name = "incidents/form.html"
    context_object_name = "incident"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "The incident has been updated.")
        return response

    def get_success_url(self):
        return reverse("incidents:detail", kwargs={"pk": self.object.pk})


class IncidentDeleteView(UserPassesTestMixin, DeleteView):
    """Administrators only. Anonymous: login page. Simple user: 403."""
    model = Incident
    template_name = "incidents/confirm_delete.html"
    context_object_name = "incident"
    success_url = reverse_lazy("incidents:list")

    def test_func(self):
        return is_administrator(self.request.user)

    def form_valid(self, form):
        reference = self.object.reference
        response = super().form_valid(form)
        messages.success(self.request, f"{reference} has been deleted.")
        return response