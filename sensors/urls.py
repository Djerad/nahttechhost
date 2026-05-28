from django.urls import path
from .views import (
    ReceiveSensorDataView,
    HiveSensorDataView,
    LatestSensorDataView,
    HiveSensorDataByMacView,
    LatestSensorDataByMacView,
    HiveAlertsView,
    HiveAlertsByMacView,
)

urlpatterns = [
    path('receive/', ReceiveSensorDataView.as_view(), name='receive-sensor-data'),
    path('<int:hive_id>/sensors/', HiveSensorDataView.as_view(), name='hive-sensor-data'),
    path('<int:hive_id>/sensors/latest/', LatestSensorDataView.as_view(), name='latest-sensor-data'),
    path('<int:hive_id>/alerts/', HiveAlertsView.as_view(), name='hive-alerts'),
    path('by-mac/<str:mac>/sensors/', HiveSensorDataByMacView.as_view(), name='hive-sensor-data-by-mac'),
    path('latest/by-mac/<str:mac>/', LatestSensorDataByMacView.as_view(), name='latest-sensor-data-by-mac'),
    path('by-mac/<str:mac>/alerts/', HiveAlertsByMacView.as_view(), name='hive-alerts-by-mac'),
]
