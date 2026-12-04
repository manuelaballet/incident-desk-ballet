from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from incidents.models import Incident

User = get_user_model()


class RolePolicyTests(TestCase):
    """Least privilege: owners manage their own incidents, administrators all,
    and only administrators can delete."""

    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user("owner", password="x-test-pass-1")
        cls.other = User.objects.create_user("other", password="x-test-pass-2")
        cls.admin = User.objects.create_user("admin1", password="x-test-pass-3", is_staff=True)
        cls.mine = Incident.objects.create(title="Owner incident", description="Owned by the owner user.", created_by=cls.owner)
        cls.theirs = Incident.objects.create(title="Other incident", description="Owned by the other user.", created_by=cls.other)

    # ---- visibility
    def test_simple_user_list_shows_only_own_incidents(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse("incidents:list"))
        self.assertContains(response, "Owner incident")
        self.assertNotContains(response, "Other incident")

    def test_administrator_list_shows_all_incidents(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("incidents:list"))
        self.assertContains(response, "Owner incident")
        self.assertContains(response, "Other incident")

    def test_simple_user_cannot_open_another_users_incident(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse("incidents:detail", args=[self.theirs.pk]))
        self.assertEqual(response.status_code, 404)

    def test_administrator_can_open_any_incident(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("incidents:detail", args=[self.theirs.pk]))
        self.assertEqual(response.status_code, 200)

    # ---- modification
    def test_owner_can_edit_own_incident(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse("incidents:update", args=[self.mine.pk]),
            {"title": "Owner edited", "description": "Edited by its owner."},
        )
        self.assertEqual(response.status_code, 302)
        self.mine.refresh_from_db()
        self.assertEqual(self.mine.title, "Owner edited")

    def test_simple_user_cannot_edit_another_users_incident(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse("incidents:update", args=[self.theirs.pk]),
            {"title": "Hijacked title", "description": "Should never be saved."},
        )
        self.assertEqual(response.status_code, 404)
        self.theirs.refresh_from_db()
        self.assertEqual(self.theirs.title, "Other incident")

    def test_administrator_can_edit_any_incident_without_changing_owner(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("incidents:update", args=[self.theirs.pk]),
            {"title": "Admin edited", "description": "Edited by an administrator."},
        )
        self.assertEqual(response.status_code, 302)
        self.theirs.refresh_from_db()
        self.assertEqual(self.theirs.title, "Admin edited")
        self.assertEqual(self.theirs.created_by, self.other)

    # ---- deletion (administrators only)
    def test_simple_user_cannot_delete_even_own_incident(self):
        self.client.force_login(self.owner)
        url = reverse("incidents:delete", args=[self.mine.pk])
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.assertTrue(Incident.objects.filter(pk=self.mine.pk).exists())

    def test_anonymous_user_is_sent_to_login_for_delete(self):
        response = self.client.post(reverse("incidents:delete", args=[self.mine.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])
        self.assertTrue(Incident.objects.filter(pk=self.mine.pk).exists())

    def test_administrator_can_delete_any_incident(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("incidents:delete", args=[self.theirs.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Incident.objects.filter(pk=self.theirs.pk).exists())