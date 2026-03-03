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
        # Profile is created by signal or manually in some setups, let's ensure it's there
        self.profile, _ = Profile.objects.get_or_create(user=self.user, role='Participant')
        self.client.login(username='testuser', password='password123')

        self.organizer = User.objects.create_user(username='organizer', password='password123')
        self.org_profile, _ = Profile.objects.get_or_create(user=self.organizer, role='Organizer')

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

class OrganizerDashboardTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.organizer = User.objects.create_user(username='org1', password='password123')
        self.profile = Profile.objects.create(user=self.organizer, role='Organizer')
        self.client.login(username='org1', password='password123')

        self.participant = User.objects.create_user(username='part1', password='password123')
        Profile.objects.create(user=self.participant, role='Participant')

    def test_organizer_dashboard_access_denied_for_participant(self):
        self.client.login(username='part1', password='password123')
        response = self.client.get(reverse('organizer_dashboard'))
        self.assertRedirects(response, reverse('home'))

    def test_organizer_dashboard_access_allowed_for_organizer(self):
        response = self.client.get(reverse('organizer_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_organizer_sees_only_their_events(self):
        other_org = User.objects.create_user(username='org2', password='password123')
        Event.objects.create(title="My Event", date="2026-05-05", time="10:00", capacity=10, seats_available=10, instructor=self.organizer)
        Event.objects.create(title="Other Event", date="2026-05-05", time="10:00", capacity=10, seats_available=10, instructor=other_org)

        response = self.client.get(reverse('organizer_dashboard'))
        self.assertContains(response, "My Event")
        self.assertNotContains(response, "Other Event")
