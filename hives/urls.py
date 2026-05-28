from django.urls import path
from hives.views import CreateHiveView, UserHivesView, HiveByMacView, HiveDetailView

urlpatterns = [
    path("create/", CreateHiveView.as_view(), name="create-hive"),
    path('<int:user_id>/hives/', UserHivesView.as_view(), name='user-hives'),
    path('by-mac/<str:mac>/', HiveByMacView.as_view(), name='hive-by-mac'),
    path('<int:hive_id>/', HiveDetailView.as_view(), name='hive-detail'),
]