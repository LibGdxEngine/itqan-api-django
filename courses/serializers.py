from rest_framework import serializers
from django.conf import settings
from .models import Course, Module, Lesson, Professor, FAQ


class ProfessorSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    
    class Meta:
        model = Professor
        fields = ("id", "name", "image", "description")
    
    def get_image(self, obj):
        if obj.image:
            return f"{settings.MEDIA_URL}{obj.image.name}"
        return None


class LessonPublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ("id", "title", "order", "is_preview")  # keep it minimal


class ModulePublicSerializer(serializers.ModelSerializer):
    lessons = LessonPublicSerializer(many=True, read_only=True)

    class Meta:
        model = Module
        fields = ("id", "title", "order", "lessons")


class CourseListSerializer(serializers.ModelSerializer):
    professors = ProfessorSerializer(many=True, read_only=True)
    modules_count = serializers.IntegerField(read_only=True)
    lessons_count = serializers.IntegerField(read_only=True)
    cover_image = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ("id", "title", "slug", "price", "is_published", "cover_image", "duration", "level", "modules_count",
                  "lessons_count", "professors")
    
    def get_cover_image(self, obj):
        if obj.cover_image:
            return f"{settings.MEDIA_URL}{obj.cover_image.name}"
        return None


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ("id", "question", "answer")


class CourseCatalogSerializer(serializers.ModelSerializer):
    professors = ProfessorSerializer(many=True, read_only=True)
    modules = ModulePublicSerializer(many=True, read_only=True)
    faqs = FAQSerializer(many=True, read_only=True)
    is_unlocked = serializers.SerializerMethodField()
    cover_image = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = (
            "id", "title", "slug", "description", "price", "is_published",
            "cover_image", "duration", "level", "modules_count", "lessons_count",
            "professors", "modules", "faqs", "is_unlocked"
        )

    def _user_has_access(self):
        return bool(self.context.get("user_has_access"))

    def get_is_unlocked(self, obj: Lesson):
        return self._user_has_access()
    
    def get_cover_image(self, obj):
        if obj.cover_image:
            return f"{settings.MEDIA_URL}{obj.cover_image.name}"
        return None


# For private endpoint
class LessonLearnSerializer(serializers.ModelSerializer):
    is_unlocked = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = ("id", "title", "order", "is_preview", "is_unlocked", "content")

    def _user_has_access(self):
        return bool(self.context.get("user_has_access"))

    def get_is_unlocked(self, obj: Lesson):
        return self._user_has_access() or obj.is_preview
    
    def get_cover_image(self, obj):
        if obj.cover_image:
            return f"{settings.MEDIA_URL}{obj.cover_image.name}"
        return None


class ModuleLearnSerializer(serializers.ModelSerializer):
    lessons = LessonLearnSerializer(many=True, read_only=True)

    class Meta:
        model = Module
        fields = ("id", "title", "order", "lessons")


class CourseLearnSerializer(serializers.ModelSerializer):
    is_unlocked = serializers.SerializerMethodField()
    professors = ProfessorSerializer(many=True, read_only=True)
    modules = ModuleLearnSerializer(many=True, read_only=True)
    cover_image = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = (
            "id", "title", "slug", "description", "cover_image", "duration", "level",
            "modules", "professors", "is_unlocked"
        )

    def _user_has_access(self):
        return bool(self.context.get("user_has_access"))

    def get_is_unlocked(self, obj: Lesson):
        return self._user_has_access()
    
    def get_cover_image(self, obj):
        if obj.cover_image:
            return f"{settings.MEDIA_URL}{obj.cover_image.name}"
        return None
