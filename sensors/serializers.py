from .models import SensorAlert, SensorData
from rest_framework import serializers


class SensorAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = SensorAlert
        fields = ['id', 'hive', 'sensor_data', 'alert_type', 'message', 'value', 'previous_value', 'is_read', 'created_at']


class SensorDataSerializer(serializers.ModelSerializer):
    alerts = SensorAlertSerializer(many=True, read_only=True)

    class Meta:
        model = SensorData
        fields = ['id', 'hive', 'temperature', 'humidity', 'temperature_2', 'humidity_2', 'gas_detected', 'motion_detected', 'hive_moved', 'weight', 'latitude', 'longitude', 'date', 'recorded_at', 'alerts']
