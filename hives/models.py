from django.db import models
from users.models import User

class Hive(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hives', null=True, blank=True) 
    name = models.CharField(max_length=100, default='Hive Unknown')
    created_at = models.DateTimeField(auto_now_add=True)  # لا تضع default هنا!
    mac_address = models.CharField(max_length=17, unique=True, null=True, blank=True)  # ← add
    
    def __str__(self):
        return f"{self.name} - {self.user.email if self.user else 'No User'}"
        