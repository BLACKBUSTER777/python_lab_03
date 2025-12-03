from django.contrib import admin
from .models import City, ActivityLog

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'country')
    search_fields = ['name', 'country']

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'action', 'city', 'message')
    list_filter = ('action', 'created_at')
    search_fields = ('message',)
