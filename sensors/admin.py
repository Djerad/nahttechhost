from django.contrib import admin
from .models import SensorAlert, SensorData

admin.site.register(SensorData)
admin.site.register(SensorAlert)
