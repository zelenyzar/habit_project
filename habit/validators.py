from django.core.exceptions import ValidationError


def validate_periodicity(value):
    """Периодичность: от 1 раза в день до 1 раза в 7 дней."""
    if not 1 <= value <= 7:
        raise ValidationError("Периодичность должна быть от 1 до 7 дней.")


def validate_duration(value):
    """Время выполнения — не больше 2 минут (120 секунд)."""
    if value > 2:
        raise ValidationError(
            "Время выполнения не должно превышать 120 секунд (2 минуты)."
        )
