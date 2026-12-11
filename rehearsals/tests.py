"""Тесты форм, представлений и доступа к репетициям (ПР11, ПР14)."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from bands.models import Band
from rehearsals.forms import RehearsalFilterForm, RehearsalForm
from rehearsals.models import Rehearsal

User = get_user_model()

PASSWORD = "Bandly-Test-2026"


def make_band(name="Nirvana"):
    return Band.objects.create(
        name=name,
        foundation_date="2026-01-01",
        required_instrument="Гитара",
        is_active=True,
    )


def make_user(username="musician", name="Курт Музыкант"):
    return User.objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password=PASSWORD,
        name=name,
    )


def future(days=30):
    return timezone.localdate() + timedelta(days=days)


class RehearsalFilterFormTests(TestCase):
    def test_empty_query_is_valid(self):
        form = RehearsalFilterForm({})
        self.assertTrue(form.is_valid())

    def test_bad_date_is_invalid(self):
        form = RehearsalFilterForm({"date": "not-a-date"})
        self.assertFalse(form.is_valid())
        self.assertIn("date", form.errors)

    def test_unknown_band_is_invalid(self):
        form = RehearsalFilterForm({"band": "999999"})
        self.assertFalse(form.is_valid())

    def test_unknown_sort_is_invalid(self):
        form = RehearsalFilterForm({"sort": "nope"})
        self.assertFalse(form.is_valid())


class RehearsalFormTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.band = make_band()

    def make_rehearsal(self, days, status=Rehearsal.Status.ACTIVE):
        return Rehearsal.objects.create(
            band=self.band,
            user=self.user,
            rehearsal_date=future(days),
            participants=2,
            status=status,
        )

    def test_past_date_is_invalid(self):
        form = RehearsalForm(
            {
                "band": self.band.pk,
                "rehearsal_date": "2020-01-01",
                "participants": 2,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("rehearsal_date", form.errors)

    def test_double_booking_is_invalid(self):
        self.make_rehearsal(10)
        form = RehearsalForm(
            {
                "band": self.band.pk,
                "rehearsal_date": future(10).isoformat(),
                "participants": 2,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertTrue(form.non_field_errors())

    def test_cancelled_date_is_allowed(self):
        self.make_rehearsal(10, Rehearsal.Status.CANCELLED)
        form = RehearsalForm(
            {
                "band": self.band.pk,
                "rehearsal_date": future(10).isoformat(),
                "participants": 2,
            }
        )
        self.assertTrue(form.is_valid())

    def test_participants_bounds(self):
        for value, ok in [("0", False), ("101", False), ("5", True)]:
            form = RehearsalForm(
                {
                    "band": self.band.pk,
                    "rehearsal_date": future(10).isoformat(),
                    "participants": value,
                }
            )
            self.assertEqual(form.is_valid(), ok, value)

    def test_edit_itself_is_allowed(self):
        rehearsal = self.make_rehearsal(10)
        form = RehearsalForm(
            {
                "band": self.band.pk,
                "rehearsal_date": future(10).isoformat(),
                "participants": 3,
            },
            instance=rehearsal,
        )
        self.assertTrue(form.is_valid())


class RehearsalViewsTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client = Client()
        self.client.force_login(self.user)
        self.band = make_band()
        self.rehearsal = Rehearsal.objects.create(
            band=self.band,
            user=self.user,
            rehearsal_date=future(10),
            participants=2,
            status=Rehearsal.Status.ACTIVE,
        )

    def test_create_redirects_and_saves_active(self):
        response = self.client.post(
            reverse("rehearsals:create"),
            {
                "band": self.band.pk,
                "rehearsal_date": future(20).isoformat(),
                "participants": 3,
            },
        )
        self.assertEqual(response.status_code, 302)
        created = Rehearsal.objects.get(
            band=self.band, rehearsal_date=future(20)
        )
        self.assertEqual(created.status, Rehearsal.Status.ACTIVE)

    def test_create_busy_returns_error(self):
        response = self.client.post(
            reverse("rehearsals:create"),
            {
                "band": self.band.pk,
                "rehearsal_date": future(10).isoformat(),
                "participants": 3,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Rehearsal.objects.count(), 1)

    def test_update_missing_returns_404(self):
        response = self.client.get(reverse("rehearsals:update", args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_cancel_post_changes_status(self):
        response = self.client.post(
            reverse("rehearsals:cancel", args=[self.rehearsal.pk])
        )
        self.assertEqual(response.status_code, 302)
        self.rehearsal.refresh_from_db()
        self.assertEqual(
            self.rehearsal.status, Rehearsal.Status.CANCELLED
        )

    def test_cancel_get_is_not_allowed(self):
        response = self.client.get(
            reverse("rehearsals:cancel", args=[self.rehearsal.pk])
        )
        self.assertEqual(response.status_code, 405)

    def test_cancel_twice_returns_404(self):
        url = reverse("rehearsals:cancel", args=[self.rehearsal.pk])
        self.client.post(url)
        self.assertEqual(self.client.post(url).status_code, 404)

    def test_cancelled_does_not_block_date(self):
        self.rehearsal.status = Rehearsal.Status.CANCELLED
        self.rehearsal.save(update_fields=["status"])
        response = self.client.get(
            "/bands/available/",
            {"date": future(10).isoformat()},
        )
        self.assertContains(response, self.band.name)

    def test_manager_methods(self):
        self.assertIn(self.rehearsal, Rehearsal.objects.active())
        self.assertFalse(Rehearsal.objects.cancelled().exists())
        self.assertFalse(Rehearsal.objects.completed().exists())
        self.assertIn(
            self.rehearsal,
            Rehearsal.objects.for_date(future(10)),
        )


class RehearsalAccessTests(TestCase):
    """Ограничение репетиций по владельцу и праву отмены (ПР14)."""

    def setUp(self):
        self.owner = make_user("owner", "Организатор")
        self.another = make_user("another", "Другой пользователь")
        self.band = make_band()
        self.own = Rehearsal.objects.create(
            band=self.band,
            user=self.owner,
            rehearsal_date=future(10),
            participants=2,
            status=Rehearsal.Status.ACTIVE,
        )
        self.foreign = Rehearsal.objects.create(
            band=make_band("The Beatles"),
            user=self.another,
            rehearsal_date=future(20),
            participants=3,
            status=Rehearsal.Status.ACTIVE,
        )
        self.client = Client()
        self.client.force_login(self.owner)

    def test_cancel_permission_exists(self):
        permission = Permission.objects.get(
            codename="cancel_rehearsal",
            content_type__app_label="rehearsals",
        )
        self.assertEqual(
            permission.name, "Может отменять любые репетиции"
        )

    def test_anonymous_is_redirected_to_login(self):
        guest = Client()
        targets = [
            ("get", reverse("rehearsals:list")),
            ("get", reverse("rehearsals:detail", args=[self.own.pk])),
            ("get", reverse("rehearsals:create")),
            ("get", reverse("rehearsals:update", args=[self.own.pk])),
            ("post", reverse("rehearsals:cancel", args=[self.own.pk])),
        ]
        for method, url in targets:
            with self.subTest(url=url, method=method):
                response = getattr(guest, method)(url)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(
                    response.url.startswith(reverse("users:login"))
                )

    def test_list_shows_only_own_rehearsals(self):
        response = self.client.get(reverse("rehearsals:list"))
        self.assertEqual(response.status_code, 200)
        shown = [item["id"] for item in response.context["rehearsals"]]
        self.assertEqual(shown, [self.own.pk])

    def test_foreign_detail_returns_404(self):
        url = reverse("rehearsals:detail", args=[self.foreign.pk])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_foreign_update_returns_404(self):
        url = reverse("rehearsals:update", args=[self.foreign.pk])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_cancel_foreign_returns_404(self):
        url = reverse("rehearsals:cancel", args=[self.foreign.pk])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 404)
        self.foreign.refresh_from_db()
        self.assertEqual(self.foreign.status, Rehearsal.Status.ACTIVE)

    def test_create_assigns_current_user(self):
        response = self.client.post(
            reverse("rehearsals:create"),
            {
                "band": self.band.pk,
                "rehearsal_date": future(30).isoformat(),
                "participants": 4,
            },
        )
        self.assertEqual(response.status_code, 302)
        created = Rehearsal.objects.get(rehearsal_date=future(30))
        self.assertEqual(created.user, self.owner)

    def test_manager_sees_and_cancels_foreign_rehearsal(self):
        managers = Group.objects.create(name="Менеджеры репетиций")
        managers.permissions.add(
            Permission.objects.get(codename="cancel_rehearsal")
        )
        self.owner.groups.add(managers)
        response = self.client.get(reverse("rehearsals:list"))
        shown = [item["id"] for item in response.context["rehearsals"]]
        self.assertCountEqual(shown, [self.own.pk, self.foreign.pk])
        url = reverse("rehearsals:cancel", args=[self.foreign.pk])
        self.assertEqual(self.client.post(url).status_code, 302)
        self.foreign.refresh_from_db()
        self.assertEqual(
            self.foreign.status, Rehearsal.Status.CANCELLED
        )
