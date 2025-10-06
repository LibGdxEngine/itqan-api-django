from django.contrib import admin
from .models import Course, Module, Lesson, Professor, FAQ


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1

class ModuleInline(admin.StackedInline):
    model = Module
    extra = 1
    show_change_link = True

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("course", "question")
    search_fields = ("question", "course__title")

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "price", "is_published", "duration", "level", "get_modules_count", "get_lessons_count")

    def get_modules_count(self, obj):
        return obj.modules.count()
    get_modules_count.short_description = "Modules"

    def get_lessons_count(self, obj):
        return obj.lessons_count  # property from model
    get_lessons_count.short_description = "Lessons"


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "order")
    list_filter = ("course",)
    search_fields = ("title",)
    inlines = [LessonInline]

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "module", "order", "is_preview")
    list_filter = ("module", "is_preview")
    search_fields = ("title",)

@admin.register(Professor)
class ProfessorAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
