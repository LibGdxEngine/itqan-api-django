from django.contrib import admin
from .models import Purchase, RegistrationCode


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ("user", "course", "access_type", "price_paid", "created_at", "expires_at")
    list_filter = ("access_type", "created_at")
    search_fields = ("user__username", "course__title")

@admin.register(RegistrationCode)
class RegistrationCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "course", "is_active", "used_by", "used_at", "created_at")
    list_filter = ("course", "is_active")
    search_fields = ("code", "course__title", "used_by__email")
    readonly_fields = ("code", "used_by", "used_at", "created_at")

    def save_model(self, request, obj, form, change):
        # Ensure code is auto-generated if not set
        if not obj.code:
            obj.code = obj.generate_code()
        super().save_model(request, obj, form, change)