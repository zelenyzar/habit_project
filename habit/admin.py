from django.contrib import admin

from .models import Habit


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "action",
        "time",
        "periodicity",
        "is_pleasant",
        "is_public",
    )
    list_filter = ("is_pleasant", "is_public", "periodicity")
    search_fields = ("action", "place", "user__username")
    ordering = ("-created_at",)

    fieldsets = (
        (
            "Основное",
            {
                "fields": (
                    "user",
                    "action",
                    "place",
                    "time",
                    "periodicity",
                    "duration_minutes",
                )
            },
        ),
        (
            "Тип привычки",
            {
                "fields": (
                    "is_pleasant",
                    "related_habit",
                    "reward",
                )
            },
        ),
        ("Дополнительно", {"fields": ("is_public",)}),
    )
