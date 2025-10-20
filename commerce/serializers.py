from rest_framework import serializers

from courses.models import Course
from .models import Purchase, RegistrationCode

class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "title", "slug", "description", "cover_image", "price", "level", "duration"]


class PurchaseSerializer(serializers.ModelSerializer):
    is_active = serializers.ReadOnlyField()
    course = CourseSerializer(read_only=True)
    progress = serializers.SerializerMethodField()
    class Meta:
        model = Purchase
        fields = ("id", "user", "course", "access_type", "duration_days",
                  "price_paid", "created_at", "expires_at", "is_active", "progress")
        read_only_fields = ("user", "created_at", "expires_at", "is_active")

    def get_progress(self, obj):
        """Compute user's progress for this course."""
        user = self.context["request"].user
        return obj.course.get_user_progress(user)

    def validate(self, attrs):
        access_type = attrs.get("access_type")
        duration = attrs.get("duration_days")
        if access_type == Purchase.RENTAL and not duration:
            raise serializers.ValidationError("duration_days is required for rental.")
        return attrs

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)


class RegistrationCodeRedeemSerializer(serializers.Serializer):
    code = serializers.CharField()

    def validate(self, attrs):
        code_str = attrs["code"].strip().upper()
        try:
            code = RegistrationCode.objects.get(code=code_str, is_active=True)
        except RegistrationCode.DoesNotExist:
            raise serializers.ValidationError("Invalid or expired code.")
        attrs["code_obj"] = code
        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        code = validated_data["code_obj"]
        code.redeem(user)
        # Grant lifetime access
        Purchase.objects.create(
            user=user,
            course=code.course,
            access_type=Purchase.LIFETIME,
            price_paid=0,
        )
        return code