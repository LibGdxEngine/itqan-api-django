from django.conf import settings
from django.db import models
from django.utils import timezone
import uuid



class Purchase(models.Model):
    LIFETIME = "LIFETIME"
    RENTAL = "RENTAL"
    ACCESS_CHOICES = [(LIFETIME, "Lifetime"), (RENTAL, "Rental")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="purchases")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="purchases")
    access_type = models.CharField(max_length=10, choices=ACCESS_CHOICES)
    duration_days = models.PositiveIntegerField(null=True, blank=True)  # required if RENTAL
    price_paid = models.DecimalField(max_digits=8, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = [("user", "course", "access_type", "expires_at")]

    def save(self, *args, **kwargs):
        if self.access_type == self.RENTAL:
            if not self.duration_days:
                raise ValueError("duration_days required for rental access")
            self.expires_at = timezone.now() + timezone.timedelta(days=self.duration_days)
        else:
            self.expires_at = None
        super().save(*args, **kwargs)

    @property
    def is_active(self):
        if self.access_type == self.LIFETIME:
            return True
        return self.expires_at and self.expires_at > timezone.now()

    def __str__(self):
        return f"{self.user} -> {self.course} ({self.access_type})"


class RegistrationCode(models.Model):
    code = models.CharField(max_length=20, unique=True, editable=False)
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="codes")
    created_at = models.DateTimeField(auto_now_add=True)
    used_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    used_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.code} for {self.course.title}"

    def generate_code(self):
        """Create a short unique code (8 chars from UUID)."""
        return uuid.uuid4().hex[:8].upper()

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = self.generate_code()
        super().save(*args, **kwargs)

    @property
    def is_used(self):
        return self.used_by is not None

    def redeem(self, user):
        if self.is_used or not self.is_active:
            raise ValueError("This code is no longer valid.")
        self.used_by = user
        self.used_at = timezone.now()
        self.is_active = False
        self.save()
        return self