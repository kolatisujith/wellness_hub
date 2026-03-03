from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .models import Profile
from django.contrib.auth.models import User
from django.contrib import messages
from events.models import Registration, WorkshopRegistration, ProgramRegistration
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

@login_required(login_url='/users/login/')
def profile_view(request):
    event_regs = Registration.objects.filter(user=request.user).select_related('event')
    workshop_regs = WorkshopRegistration.objects.filter(user=request.user).select_related('workshop')
    program_regs = ProgramRegistration.objects.filter(user=request.user).select_related('program')
    
    context = {
        'event_regs': event_regs,
        'workshop_regs': workshop_regs,
        'program_regs': program_regs,
        'event_count': event_regs.count(),
        'workshop_count': workshop_regs.count(),
        'program_count': program_regs.count(),
        'total_registrations': event_regs.count() + workshop_regs.count() + program_regs.count(),
    }
    return render(request, 'users/profile.html', context)

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('/')
        else:
            messages.error(request, 'Invalid username or password')
    else:
        form = AuthenticationForm()
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('/')

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('/')
        else:
            for field in form:
                for error in field.errors:
                    messages.error(request, f"{field.label}: {error}")
    else:
        form = UserCreationForm()
    return render(request, 'users/register.html', {'form': form})
