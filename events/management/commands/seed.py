from django.core.management.base import BaseCommand
from faker import Faker
from events.models import Event, Workshop, Program
from django.contrib.auth.models import User
from users.models import Profile
import datetime
import random

class Command(BaseCommand):
    help = 'Seeds the database with sample data for events, workshops, and programs.'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')
        fake = Faker()

        # Clear existing data
        Event.objects.all().delete()
        Workshop.objects.all().delete()
        Program.objects.all().delete()
        # Optionally clear users who aren't superusers
        User.objects.filter(is_superuser=False).delete()

        # Create some Organizers
        organizers = []
        organizer_names = ["Sarah", "David", "Emma", "Alex", "Dr. Anya", "Kenji", "Isabelle"]
        for name in organizer_names:
            username = name.lower().replace(" ", "_").replace(".", "")
            user, created = User.objects.get_or_create(username=username, email=f"{username}@example.com")
            if created:
                user.set_password('password123')
                user.first_name = name
                user.save()
            
            # Ensure Profile exists with Organizer role
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.role = 'Organizer'
            profile.save()
            organizers.append(user)

        # Seed Events
        event_names = [
            'Yoga Session', 'Meditation Workshop', 'Nutrition Guide', 
            'Breathwork Class', 'Sound Healing', 'Fitness Training', 'Mental Wellness'
        ]
        
        for name in event_names:
            category = name
            if 'Session' in name or 'Class' in name or 'Workshop' in name:
                category = name.split()[0]
            
            cap = random.randint(10, 50)
            Event.objects.create(
                title=name,
                description=fake.text(),
                category=category,
                date=fake.date_between(start_date='-30d', end_date='+30d'),
                time=datetime.time(hour=random.randint(9, 17), minute=random.choice([0, 15, 30, 45])),
                capacity=cap,
                seats_available=cap,
                instructor=random.choice(organizers),
            )

        # Seed Workshops
        workshops_to_seed = [
            ('Functional Strength Training', 'Fitness'),
            ('Mindfulness & Stress Relief', 'Mindfulness'),
            ('Advanced Breath Control', 'Breathwork'),
            ('Workplace Posture Mastery', 'Posture'),
            ('Stress-Free Money Habits', 'Finance'),
            ('Hormone Balance & Energy', 'Hormonal Health'),
            ('Fearless Communication', 'Communication'),
        ]
        
        for title, category in workshops_to_seed:
            Workshop.objects.create(
                title=title,
                description=fake.text(),
                date=fake.date_between(start_date='-30d', end_date='+30d'),
                time=datetime.time(hour=random.randint(9, 17), minute=random.choice([0, 15, 30, 45])),
                instructor=random.choice(organizers),
                capacity=random.randint(15, 30),
                seats_available=random.randint(5, 15),
                category=category,
            )

        # Seed Programs
        programs_to_seed = [
            {
                "title": "Digital Detox Reboot",
                "description": "A 4-week guided program to reset your relationship with technology, reduce digital distractions, and reclaim your focus and free time.",
                "duration": "4 Weeks",
                "category": "Lifestyle",
                "seats_available": 15
            },
            {
                "title": "Energy Optimization System",
                "description": "An 8-week intensive to bio-hack your energy levels through targeted nutrition, sleep strategies, and peak performance habits.",
                "duration": "8 Weeks",
                "category": "Performance",
                "seats_available": 20
            },
            {
                "title": "Stress Resilience Blueprint",
                "description": "Learn to thrive under pressure with this 6-week program focused on mindfulness, emotional regulation, and building a resilient mindset.",
                "duration": "6 Weeks",
                "category": "Balance",
                "seats_available": 25
            },
            {
                "title": "Peak Productivity Reset",
                "description": "A 30-day challenge to eliminate procrastination, master your focus, and design a workflow that doubles your output.",
                "duration": "30 Days",
                "category": "Performance",
                "seats_available": 30
            },
            {
                "title": "Morning Ritual Mastery",
                "description": "Transform your mornings to transform your life. A 21-day program to build a powerful morning routine for clarity, energy, and purpose.",
                "duration": "21 Days",
                "category": "Lifestyle",
                "seats_available": 20
            },
            {
                "title": "Emotional Stability Program",
                "description": "A 5-week course on understanding your emotional landscape, managing triggers, and cultivating a state of inner calm and stability.",
                "duration": "5 Weeks",
                "category": "Balance",
                "seats_available": 15
            },
            {
                "title": "Confidence Rebuild Journey",
                "description": "A 6-week experiential program to overcome self-doubt, build unshakeable self-belief, and project confidence in all areas of your life.",
                "duration": "6 Weeks",
                "category": "Lifestyle",
                "seats_available": 25
            },
            {
                "title": "Mind-Body Synchronization",
                "description": "An 8-week holistic program combining yoga, breathwork, and meditation to create profound harmony between your mental and physical states.",
                "duration": "8 Weeks",
                "category": "Balance",
                "seats_available": 18
            }
        ]

        for data in programs_to_seed:
            Program.objects.create(
                title=data["title"],
                description=data["description"],
                duration=data["duration"],
                instructor=random.choice(organizers),
                category=data["category"],
                seats_available=data["seats_available"]
            )

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
