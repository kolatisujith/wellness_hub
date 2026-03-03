from django.contrib import admin
from .models import Event, Registration, Workshop, Program

admin.site.register(Event)
admin.site.register(Registration)
admin.site.register(Workshop)
admin.site.register(Program)
