from datetime import datetime, timedelta

from django.utils import timezone
from .models import SensorAlert, SensorData
from .serializers import SensorAlertSerializer, SensorDataSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from hives.models import Hive


TEMPERATURE_CHANGE_THRESHOLD = 2.0
HUMIDITY_CHANGE_THRESHOLD = 2.0
WEIGHT_CHANGE_THRESHOLD = 1.0


def create_sensor_alerts(sensor_data, previous_data=None):
    alerts = []

    def add_alert(alert_type, message, value=None, previous_value=None):
        alerts.append(SensorAlert(
            hive=sensor_data.hive,
            sensor_data=sensor_data,
            alert_type=alert_type,
            message=message,
            value=value,
            previous_value=previous_value,
        ))

    def add_change_alert(field_name, label, threshold, unit, alert_type):
        current_value = getattr(sensor_data, field_name)
        previous_value = getattr(previous_data, field_name, None) if previous_data else None
        if current_value is None or previous_value is None:
            return

        difference = abs(current_value - previous_value)
        if difference >= threshold:
            add_alert(
                alert_type,
                f"{label} changed by {difference:.1f}{unit}",
                current_value,
                previous_value,
            )

    add_change_alert('temperature', 'Temperature', TEMPERATURE_CHANGE_THRESHOLD, 'C', 'temperature_change')
    add_change_alert('temperature_2', 'Temperature 2', TEMPERATURE_CHANGE_THRESHOLD, 'C', 'temperature_2_change')
    add_change_alert('humidity', 'Humidity', HUMIDITY_CHANGE_THRESHOLD, '%', 'humidity_change')
    add_change_alert('humidity_2', 'Humidity 2', HUMIDITY_CHANGE_THRESHOLD, '%', 'humidity_2_change')
    add_change_alert('weight', 'Weight', WEIGHT_CHANGE_THRESHOLD, 'kg', 'weight_change')

    if sensor_data.motion_detected:
        add_alert('motion_detected', 'Motion detected near hive')

    if sensor_data.hive_moved:
        add_alert('hive_moved', 'Hive movement detected')

    if sensor_data.gas_detected:
        add_alert('gas_detected', 'Gas detected near hive')

    if alerts:
        SensorAlert.objects.bulk_create(alerts)


def apply_period_filter(queryset, request):
    period = request.query_params.get('period')
    if not period:
        return queryset

    date_str = request.query_params.get('date')
    if date_str:
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return queryset
    else:
        target_date = timezone.localdate()

    if period == 'day':
        return queryset.filter(date=target_date)

    if period == 'week':
        start = target_date - timedelta(days=target_date.weekday())
        end = start + timedelta(days=6)
        return queryset.filter(date__range=[start, end])

    if period == 'month':
        return queryset.filter(date__year=target_date.year, date__month=target_date.month)

    return queryset


class ReceiveSensorDataView(APIView):
    def post(self, request):
        hive_id = request.data.get('hive_id')
        mac_address = request.data.get('mac_address')
        hive = None

        if hive_id:
            hive = Hive.objects.filter(id=hive_id).first()
            if not hive:
                return Response({"error": "Hive not found"}, status=status.HTTP_404_NOT_FOUND)
        elif mac_address:
            mac_address = mac_address.strip().lower()
            hive = Hive.objects.filter(mac_address__iexact=mac_address).first()
            if not hive:
                hive = Hive.objects.create(name=f'Hive {mac_address}', mac_address=mac_address)
        else:
            return Response({"error": "hive_id or mac_address is required"}, status=status.HTTP_400_BAD_REQUEST)

        previous_data = SensorData.objects.filter(hive=hive).order_by('-recorded_at').first()
        data = {
            'hive': hive.id,
            'temperature': request.data.get('temperature'),
            'humidity': request.data.get('humidity'),
            'temperature_2': request.data.get('temperature_2'),
            'humidity_2': request.data.get('humidity_2'),
            'gas_detected': request.data.get('gas_detected', False),
            'motion_detected': request.data.get('motion_detected', False),
            'hive_moved': request.data.get('hive_moved', False),
            'weight': request.data.get('weight'),
            'latitude': request.data.get('latitude'),
            'longitude': request.data.get('longitude'),
        }
        serializer = SensorDataSerializer(data=data)
        if serializer.is_valid():
            sensor_data = serializer.save()
            create_sensor_alerts(sensor_data, previous_data)
            return Response(SensorDataSerializer(sensor_data).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class HiveSensorDataView(APIView):
    def get(self, request, hive_id):
        hive = Hive.objects.filter(id=hive_id).first()
        if not hive:
            return Response({"error": "Hive not found"}, status=status.HTTP_404_NOT_FOUND)

        sensor_data = apply_period_filter(SensorData.objects.filter(hive=hive), request)
        if not request.query_params.get('period'):
            sensor_data = sensor_data.order_by('-recorded_at')[:20]
        else:
            sensor_data = sensor_data.order_by('-recorded_at')

        serializer = SensorDataSerializer(sensor_data, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class LatestSensorDataView(APIView):
    def get(self, request, hive_id):
        hive = Hive.objects.filter(id=hive_id).first()
        if not hive:
            return Response({"error": "Hive not found"}, status=status.HTTP_404_NOT_FOUND)

        latest = SensorData.objects.filter(hive=hive).order_by('-recorded_at').first()
        if not latest:
            return Response({"error": "No sensor data yet"}, status=status.HTTP_404_NOT_FOUND)

        serializer = SensorDataSerializer(latest)
        return Response(serializer.data, status=status.HTTP_200_OK)


class HiveSensorDataByMacView(APIView):
    def get(self, request, mac):
        hive = Hive.objects.filter(mac_address__iexact=mac.strip().lower()).first()
        if not hive:
            return Response({"error": "Hive not found"}, status=status.HTTP_404_NOT_FOUND)

        sensor_data = apply_period_filter(SensorData.objects.filter(hive=hive), request)
        if not request.query_params.get('period'):
            sensor_data = sensor_data.order_by('-recorded_at')[:20]
        else:
            sensor_data = sensor_data.order_by('-recorded_at')

        serializer = SensorDataSerializer(sensor_data, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class LatestSensorDataByMacView(APIView):
    def get(self, request, mac):
        hive = Hive.objects.filter(mac_address__iexact=mac.strip().lower()).first()
        if not hive:
            return Response({"error": "Hive not found"}, status=status.HTTP_404_NOT_FOUND)

        latest = SensorData.objects.filter(hive=hive).order_by('-recorded_at').first()
        if not latest:
            return Response({"error": "No sensor data yet"}, status=status.HTTP_404_NOT_FOUND)

        serializer = SensorDataSerializer(latest)
        return Response(serializer.data, status=status.HTTP_200_OK)


class HiveAlertsView(APIView):
    def get(self, request, hive_id):
        hive = Hive.objects.filter(id=hive_id).first()
        if not hive:
            return Response({"error": "Hive not found"}, status=status.HTTP_404_NOT_FOUND)

        alerts = SensorAlert.objects.filter(hive=hive).order_by('-created_at')[:50]
        serializer = SensorAlertSerializer(alerts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class HiveAlertsByMacView(APIView):
    def get(self, request, mac):
        hive = Hive.objects.filter(mac_address__iexact=mac.strip().lower()).first()
        if not hive:
            return Response({"error": "Hive not found"}, status=status.HTTP_404_NOT_FOUND)

        alerts = SensorAlert.objects.filter(hive=hive).order_by('-created_at')[:50]
        serializer = SensorAlertSerializer(alerts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
