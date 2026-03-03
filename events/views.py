from django.shortcuts import render, get_object_or_404, redirect
from .models import Event, Workshop, Program, Registration, WorkshopRegistration, ProgramRegistration
from .forms import WorkshopForm, EventForm, ProgramForm, ContactForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import F

def home(request):
    return render(request, 'events/home.html')

from django.db import transaction
from django.db.models import F

@login_required(login_url='/users/login/')
def register_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if event.is_past:
        messages.error(request, f"Sorry, {event.title} has already passed.")
    elif Registration.objects.filter(user=request.user, event=event).exists():
        messages.warning(request, f"You are already registered for {event.title}.")
    else:
        with transaction.atomic():
            # Refresh the event from the database to get the latest seat count
            event_for_update = Event.objects.select_for_update().get(id=event_id)
            if event_for_update.seats_available > 0:
                Registration.objects.create(user=request.user, event=event_for_update)
                event_for_update.seats_available = F('seats_available') - 1
                event_for_update.save()
                messages.success(request, f"Successfully registered for {event.title}!")
            else:
                messages.error(request, f"Sorry, {event.title} is fully booked.")
    return redirect('event_detail', event_id=event.id)

@login_required(login_url='/users/login/')
def register_workshop(request, workshop_id):
    workshop = get_object_or_404(Workshop, id=workshop_id)
    if workshop.is_past:
        messages.error(request, f"Sorry, {workshop.title} has already passed.")
    elif WorkshopRegistration.objects.filter(user=request.user, workshop=workshop).exists():
        messages.warning(request, f"You are already enrolled in {workshop.title}.")
    else:
        with transaction.atomic():
            workshop_for_update = Workshop.objects.select_for_update().get(id=workshop_id)
            if workshop_for_update.seats_available > 0:
                WorkshopRegistration.objects.create(user=request.user, workshop=workshop_for_update)
                workshop_for_update.seats_available = F('seats_available') - 1
                workshop_for_update.save()
                messages.success(request, f"Successfully enrolled in {workshop.title}!")
            else:
                messages.error(request, f"Sorry, {workshop.title} is fully booked.")
    return redirect('workshop_detail', workshop_id=workshop.id)

@login_required(login_url='/users/login/')
def register_program(request, program_id):
    program = get_object_or_404(Program, id=program_id)
    if ProgramRegistration.objects.filter(user=request.user, program=program).exists():
        messages.warning(f"You are already joined in {program.title}.")
    else:
        with transaction.atomic():
            program_for_update = Program.objects.select_for_update().get(id=program_id)
            if program_for_update.seats_available > 0:
                ProgramRegistration.objects.create(user=request.user, program=program_for_update)
                program_for_update.seats_available = F('seats_available') - 1
                program_for_update.save()
                messages.success(request, f"Successfully joined {program.title}!")
            else:
                messages.error(request, f"Sorry, {program.title} is fully booked.")
    return redirect('program_detail', program_id=program.id)

def events_page(request):
    events = Event.objects.all()
    category = request.GET.get('category')
    search = request.GET.get('search')

    if category and category != "All":
        events = events.filter(category=category)

    if search:
        events = events.filter(title__icontains=search)

    context = {
        'events': events,
        'selected_category': category,
        'search_query': search,
    }
    return render(request, 'events/events.html', context)

def workshops_page(request):
    workshops = Workshop.objects.all()

    category = request.GET.get('category')
    search = request.GET.get('search')

    if category and category != "All":
        workshops = workshops.filter(category=category)

    if search:
        workshops = workshops.filter(title__icontains=search)

    context = {
        'workshops': workshops,
        'selected_category': category,
        'search_query': search,
    }
    return render(request, 'events/workshops.html', context)

def programs_page(request):
    programs = Program.objects.all()

    category = request.GET.get('category')
    search = request.GET.get('search')

    if category and category != "All":
        programs = programs.filter(category=category)

    if search:
        programs = programs.filter(title__icontains=search)

    context = {
        'programs': programs,
        'selected_category': category,
        'search_query': search,
    }
    return render(request, 'events/programs.html', context)

def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    return render(request, 'events/event_detail.html', {'event': event})

def workshop_detail(request, workshop_id):
    workshop = get_object_or_404(Workshop, id=workshop_id)
    return render(request, 'events/workshop_detail.html', {'workshop': workshop})

def program_detail(request, program_id):
    program = get_object_or_404(Program, id=program_id)
    return render(request, 'events/program_detail.html', {'program': program})

def about_page(request):
    return render(request, 'events/about.html')

@login_required(login_url='/users/login/')
def organizer_dashboard(request):
    if request.user.profile.role != 'Organizer':
        messages.error(request, "Access denied. You must be an organizer to view this page.")
        return redirect('home')
    
    my_events = Event.objects.filter(instructor=request.user)
    my_workshops = Workshop.objects.filter(instructor=request.user)
    my_programs = Program.objects.filter(instructor=request.user)
    
    # We can fetch registrations for each
    event_registrations = Registration.objects.filter(event__in=my_events).select_related('user', 'event')
    workshop_registrations = WorkshopRegistration.objects.filter(workshop__in=my_workshops).select_related('user', 'workshop')
    program_registrations = ProgramRegistration.objects.filter(program__in=my_programs).select_related('user', 'program')
    
    context = {
        'events': my_events,
        'workshops': my_workshops,
        'programs': my_programs,
        'event_regs': event_registrations,
        'workshop_regs': workshop_registrations,
        'program_regs': program_registrations,
    }
    return render(request, 'events/organizer_dashboard.html', context)

@login_required(login_url='/users/login/')
def create_workshop(request):
    if request.user.profile.role != 'Organizer':
        messages.error(request, "Only Organizers can host workshops.")
        return redirect('home')
    
    if request.method == 'POST':
        form = WorkshopForm(request.POST, request.FILES)
        if form.is_valid():
            workshop = form.save(commit=False)
            workshop.instructor = request.user
            workshop.seats_available = workshop.capacity
            workshop.save()
            messages.success(request, f"Workshop '{workshop.title}' created successfully!")
            return redirect('organizer_dashboard')
    else:
        form = WorkshopForm()
    
    return render(request, 'events/create_workshop.html', {'form': form})

@login_required(login_url='/users/login/')
def edit_workshop(request, workshop_id):
    workshop = get_object_or_404(Workshop, id=workshop_id, instructor=request.user)
    if request.method == 'POST':
        form = WorkshopForm(request.POST, request.FILES, instance=workshop)
        if form.is_valid():
            form.save()
            messages.success(request, f"Workshop '{workshop.title}' updated successfully!")
            return redirect('organizer_dashboard')
    else:
        form = WorkshopForm(instance=workshop)
    return render(request, 'events/create_workshop.html', {'form': form, 'edit': True})

@login_required(login_url='/users/login/')
def delete_workshop(request, workshop_id):
    workshop = get_object_or_404(Workshop, id=workshop_id, instructor=request.user)
    if request.method == 'POST':
        workshop.delete()
        messages.success(request, "Workshop deleted successfully!")
    return redirect('organizer_dashboard')

@login_required(login_url='/users/login/')
def create_event(request):
    if request.user.profile.role != 'Organizer':
        messages.error(request, "Only Organizers can host events.")
        return redirect('home')
    
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.instructor = request.user
            event.seats_available = event.capacity
            event.save()
            messages.success(request, f"Event '{event.title}' created successfully!")
            return redirect('organizer_dashboard')
    else:
        form = EventForm()
    
    return render(request, 'events/create_event.html', {'form': form})

@login_required(login_url='/users/login/')
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id, instructor=request.user)
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f"Event '{event.title}' updated successfully!")
            return redirect('organizer_dashboard')
    else:
        form = EventForm(instance=event)
    return render(request, 'events/create_event.html', {'form': form, 'edit': True})

@login_required(login_url='/users/login/')
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id, instructor=request.user)
    if request.method == 'POST':
        event.delete()
        messages.success(request, "Event deleted successfully!")
    return redirect('organizer_dashboard')

@login_required(login_url='/users/login/')
def create_program(request):
    if request.user.profile.role != 'Organizer':
        messages.error(request, "Only Organizers can host programs.")
        return redirect('home')
    
    if request.method == 'POST':
        form = ProgramForm(request.POST, request.FILES)
        if form.is_valid():
            program = form.save(commit=False)
            program.instructor = request.user
            # The 'seats_available' field is directly in the form for Programs
            program.save()
            messages.success(request, f"Program '{program.title}' created successfully!")
            return redirect('organizer_dashboard')
    else:
        form = ProgramForm()
    
    return render(request, 'events/create_program.html', {'form': form})

@login_required(login_url='/users/login/')
def edit_program(request, program_id):
    program = get_object_or_404(Program, id=program_id, instructor=request.user)
    if request.method == 'POST':
        form = ProgramForm(request.POST, request.FILES, instance=program)
        if form.is_valid():
            form.save()
            messages.success(request, f"Program '{program.title}' updated successfully!")
            return redirect('organizer_dashboard')
    else:
        form = ProgramForm(instance=program)
    return render(request, 'events/create_program.html', {'form': form, 'edit': True})

@login_required(login_url='/users/login/')
def delete_program(request, program_id):
    program = get_object_or_404(Program, id=program_id, instructor=request.user)
    if request.method == 'POST':
        program.delete()
        messages.success(request, "Program deleted successfully!")
    return redirect('organizer_dashboard')

from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User

def contact_page(request):
    initial_data = {}
    if request.user.is_authenticated:
        initial_data['name'] = request.user.get_full_name() or request.user.username
        initial_data['email'] = request.user.email

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            subject = "New message from Wellness Hub contact form"
            message = f"Name: {form.cleaned_data['name']}\nEmail: {form.cleaned_data['email']}\n\nMessage:\n{form.cleaned_data['message']}"
            from_email = settings.DEFAULT_FROM_EMAIL
            recipient_list = [user.email for user in User.objects.filter(is_superuser=True)]

            send_mail(subject, message, from_email, recipient_list)
            
            messages.success(request, "Your message has been sent successfully! We will get back to you shortly.")
            return redirect('contact')
    else:
        form = ContactForm(initial=initial_data)

    organizer = User.objects.filter(is_superuser=True).first()
    return render(request, 'events/contact.html', {'form': form, 'organizer': organizer})



