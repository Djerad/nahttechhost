from django.db import models
from hives.models import Hive

class SensorData(models.Model):
    hive = models.ForeignKey(Hive, on_delete=models.CASCADE, related_name='sensor_data')
    temperature = models.FloatField(null=True, blank=True)
    humidity = models.FloatField(null=True, blank=True)
    temperature_2 = models.FloatField(null=True, blank=True)
    humidity_2 = models.FloatField(null=True, blank=True)
    gas_detected = models.BooleanField(default=False)
    motion_detected = models.BooleanField(default=False)
    hive_moved = models.BooleanField(default=False)
    weight = models.FloatField(null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    date = models.DateField(auto_now_add=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Hive {self.hive.id} - {self.recorded_at}"


class SensorAlert(models.Model):
    hive = models.ForeignKey(Hive, on_delete=models.CASCADE, related_name='alerts')
    sensor_data = models.ForeignKey(SensorData, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=50)
    message = models.CharField(max_length=255)
    value = models.FloatField(null=True, blank=True)
    previous_value = models.FloatField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.hive.id} - {self.alert_type} - {self.created_at}"
