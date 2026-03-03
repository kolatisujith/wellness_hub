from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('events/', views.events_page, name='events'),
    path('events/<int:event_id>/', views.event_detail, name='event_detail'),
    path('events/<int:event_id>/register/', views.register_event, name='register_event'),
    path('workshops/', views.workshops_page, name='workshops'),
    path('workshops/<int:workshop_id>/', views.workshop_detail, name='workshop_detail'),
    path('workshops/<int:workshop_id>/register/', views.register_workshop, name='register_workshop'),
    path('programs/', views.programs_page, name='programs'),
    path('programs/<int:program_id>/', views.program_detail, name='program_detail'),
    path('programs/<int:program_id>/register/', views.register_program, name='register_program'),
    path('about/', views.about_page, name='about'),
    path('organizer-dashboard/', views.organizer_dashboard, name='organizer_dashboard'),
    path('create-workshop/', views.create_workshop, name='create_workshop'),
    path('edit-workshop/<int:workshop_id>/', views.edit_workshop, name='edit_workshop'),
    path('delete-workshop/<int:workshop_id>/', views.delete_workshop, name='delete_workshop'),
    path('create-event/', views.create_event, name='create_event'),
    path('edit-event/<int:event_id>/', views.edit_event, name='edit_event'),
    path('delete-event/<int:event_id>/', views.delete_event, name='delete_event'),
    path('create-program/', views.create_program, name='create_program'),
    path('edit-program/<int:program_id>/', views.edit_program, name='edit_program'),
    path('delete-program/<int:program_id>/', views.delete_program, name='delete_program'),
    path('contact/', views.contact_page, name='contact'),
]
