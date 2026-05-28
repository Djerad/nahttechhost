
from rest_framework import serializers

from users.models import User
from .models import Hive


class HiveSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField()

    class Meta:
        model = Hive
        fields = ['id', 'name', 'user_id', 'mac_address', 'created_at']

    def validate_user_id(self, value):
        if not User.objects.filter(id=value).exists():
            raise serializers.ValidationError("User not found.")
        return value

    def create(self, validated_data):
        user = User.objects.get(id=validated_data['user_id'])
        return Hive.objects.create(
            user=user,
            name=validated_data['name'],
            mac_address=validated_data.get('mac_address')  # ← add
        )
    