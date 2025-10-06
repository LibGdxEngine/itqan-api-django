from rest_framework import serializers
from .models import Course, Module, Lesson, Professor, FAQ


class ProfessorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Professor
        fields = ("id", "name", "image", "description")


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ("id", "title", "order", "is_preview", "content", "video_url")


class ModuleSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Module
        fields = ("id", "title", "order", "lessons")


class CourseListSerializer(serializers.ModelSerializer):
    professors = ProfessorSerializer(many=True, read_only=True)
    modules_count = serializers.IntegerField(read_only=True)
    lessons_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Course
        fields = ("id", "title", "slug", "price", "is_published", "cover_image", "duration", "level", "modules_count", "lessons_count", "professors")


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ("id", "question", "answer")


class CourseDetailSerializer(serializers.ModelSerializer):
    professors = ProfessorSerializer(many=True, read_only=True)
    modules = ModuleSerializer(many=True, read_only=True)
    faqs = FAQSerializer(many=True, read_only=True)  # 👈 add this

    class Meta:
        model = Course
        fields = (
            "id", "title", "slug", "description", "price", "is_published",
            "cover_image", "duration", "level", "modules_count", "lessons_count",
            "professors", "modules", "faqs"  # 👈 include here
        )
