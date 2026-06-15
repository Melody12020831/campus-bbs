from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """用户信息序列化器，返回用户基本资料"""
    class Meta:
        """序列化器元数据"""
        model = User
        fields = (
            "id",
            "username",
            "student_id",
            "email",
            "nickname",
            "avatar",
            "signature",
            "department",
            "enrollment_year",
            "role",
        )
        read_only_fields = ("id", "role")


class RegisterSerializer(serializers.ModelSerializer):
    """用户注册序列化器，含密码确认校验"""
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        """序列化器元数据"""
        model = User
        fields = (
            "username",
            "student_id",
            "email",
            "password",
            "password_confirm",
            "department",
            "enrollment_year",
        )
        extra_kwargs = {"password": {"write_only": True}}

    def validate(self, data):
        """校验两次密码是否一致"""
        if data["password"] != data.pop("password_confirm"):
            raise serializers.ValidationError("两次输入的密码不一致")
        return data

    def create(self, validated_data):
        """创建新用户"""
        return User.objects.create_user(**validated_data)


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器，需提供新旧密码"""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)


from .models import BanRecord


class BanRecordSerializer(serializers.ModelSerializer):
    """封禁记录序列化器，支持管理员解禁操作"""
    class Meta:
        """序列化器元数据"""
        model = BanRecord
        fields = ("id", "user", "moderator", "reason", "expires_at", "is_active", "created_at")
        read_only_fields = ("id", "user", "moderator", "created_at")  # 用户和执行人通常不可更改

    def update(self, instance, validated_data):
        """更新封禁记录，将 is_active 设为 False 即视为解禁"""
        return super().update(instance, validated_data)
