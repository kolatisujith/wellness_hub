from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from .models import Event, Workshop, Program, Registration, WorkshopRegistration, ProgramRegistration
from users.models import Profile

class RegistrationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='password123')
        # Profile is created by signal automatically now
        self.profile = self.user.profile
        self.profile.role = 'Participant'
        self.profile.save()
        self.client.login(username='testuser', password='password123')

        self.organizer = User.objects.create_user(username='organizer', password='password123')
        self.org_profile = self.organizer.profile
        self.org_profile.role = 'Organizer'
        self.org_profile.save()

        self.future_date = timezone.now().date() + timedelta(days=10)
        self.past_date = timezone.now().date() - timedelta(days=10)

    def test_event_registration_success(self):
        event = Event.objects.create(
            title="Future Event",
            date=self.future_date,
            time="10:00:00",
            capacity=10,
            seats_available=10,
            instructor=self.organizer,
            category="Yoga"
        )
        response = self.client.get(reverse('register_event', args=[event.id]))
        self.assertEqual(Registration.objects.count(), 1)
        event.refresh_from_db()
        self.assertEqual(event.seats_available, 9)

    def test_event_registration_duplicate(self):
        event = Event.objects.create(
            title="Future Event",
            date=self.future_date,
            time="10:00:00",
            capacity=10,
            seats_available=10,
            instructor=self.organizer,
            category="Yoga"
        )
        self.client.get(reverse('register_event', args=[event.id]))
        response = self.client.get(reverse('register_event', args=[event.id]))
        self.assertEqual(Registration.objects.count(), 1) # Still 1

    def test_event_registration_no_seats(self):
        event = Event.objects.create(
            title="Full Event",
            date=self.future_date,
            time="10:00:00",
            capacity=1,
            seats_available=0,
            instructor=self.organizer,
            category="Yoga"
        )
        response = self.client.get(reverse('register_event', args=[event.id]))
        self.assertEqual(Registration.objects.count(), 0)

    def test_event_registration_past_date(self):
        event = Event.objects.create(
            title="Past Event",
            date=self.past_date,
            time="10:00:00",
            capacity=10,
            seats_available=10,
            instructor=self.organizer,
            category="Yoga"
        )
        response = self.client.get(reverse('register_event', args=[event.id]))
        self.assertEqual(Registration.objects.count(), 0)

    def test_workshop_registration_success(self):
        workshop = Workshop.objects.create(
            title="Future Workshop",
            date=self.future_date,
            time="14:00:00",
            capacity=5,
            seats_available=5,
            instructor=self.organizer,
            category="Mindfulness"
        )
        response = self.client.get(reverse('register_workshop', args=[workshop.id]))
        self.assertEqual(WorkshopRegistration.objects.count(), 1)
        workshop.refresh_from_db()
        self.assertEqual(workshop.seats_available, 4)

    def test_program_registration_success(self):
        program = Program.objects.create(
            title="Life Program",
            duration="4 Weeks",
            instructor=self.organizer,
            category="Lifestyle",
            seats_available=5
        )
        response = self.client.get(reverse('register_program', args=[program.id]))
        self.assertEqual(ProgramRegistration.objects.count(), 1)
        program.refresh_from_db()
        self.assertEqual(program.seats_available, 4)

    def test_organizer_profile_shows_instructing_sessions(self):
        self.client.login(username='organizer', password='password123')
        Event.objects.create(
            title="Teaching Event",
            date=self.future_date,
            time="10:00:00",
            capacity=10,
            seats_available=10,
            instructor=self.organizer,
            category="Yoga"
        )
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Instructor Dashboard")
        self.assertContains(response, "Teaching Event")
