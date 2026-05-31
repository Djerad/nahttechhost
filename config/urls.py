from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def hello_world(request):
    return Response({"message": "Hello world"})

urlpatterns = [
    path('api/hello/', hello_world, name='hello-world'),
    path('api/users/', include('users.urls')),
    path("api/admin/", include("hives.urls")),
    path("api/sensors/", include("sensors.urls")),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
