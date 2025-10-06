from django.db import models
from django.utils.text import slugify


class Professor(models.Model):
    name = models.CharField(max_length=150)
    image = models.ImageField(upload_to="professors/", blank=True, null=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class FAQ(models.Model):
    course = models.ForeignKey("Course", related_name="faqs", on_delete=models.CASCADE)
    question = models.CharField(max_length=255)
    answer = models.TextField()

    def __str__(self):
        return f"FAQ: {self.question[:50]}..."


class Course(models.Model):
    LEVELS = (
        ("مبتدئ", "Beginner"),
        ("متوسط", "Intermediate"),
        ("متقدم", "Advanced"),
    )

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to="course_covers/", blank=True, null=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    men_group = models.CharField(max_length=250)
    women_group = models.CharField(max_length=250)

    # New fields
    professors = models.ManyToManyField(Professor, related_name="courses", blank=True)   # <--
    duration = models.PositiveIntegerField(help_text="Duration in hours", null=True, blank=True)  # <--
    level = models.CharField(max_length=10, choices=LEVELS, default="مبتدئ")   # <--

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    @property
    def modules_count(self):
        return self.modules.count()
    modules_count.fget.short_description = "Modules"

    @property
    def lessons_count(self):
        return Lesson.objects.filter(module__course=self).count()
    lessons_count.fget.short_description = "Lessons"

class Module(models.Model):
    course = models.ForeignKey(Course, related_name="modules", on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        unique_together = [("course", "order")]

    def __str__(self):
        return f"{self.course.title} – {self.title}"

class Lesson(models.Model):
    module = models.ForeignKey(Module, related_name="lessons", on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)
    is_preview = models.BooleanField(default=False)
    content = models.TextField(blank=True)
    video_url = models.URLField(blank=True)

    class Meta:
        ordering = ["order"]
        unique_together = [("module", "order")]

    def __str__(self):
        return f"{self.module.course.title} – {self.module.title} – {self.title}"