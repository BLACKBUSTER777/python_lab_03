from django.db import models

class City(models.Model):
    name = models.CharField(max_length=100, verbose_name="Город")
    country = models.CharField(max_length=10, verbose_name="Страна", blank=True, null=True)

    class Meta:
        verbose_name = "Город"
        verbose_name_plural = "Города"
        unique_together = ('name', 'country')  # не дублируем один и тот же город с одной и той же страной

    def __str__(self):
        if self.country:
            return f"{self.name} ({self.country})"
        return self.name


class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ('add_city', 'Добавил город'),
        ('view_weather', 'Посмотрел погоду'),
        ('delete_city', 'Удалил город'),
        ('other', 'Другое'),
    ]
    action = models.CharField(max_length=50, choices=ACTION_CHOICES, default='other')
    message = models.TextField(blank=True)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Лог активности"
        verbose_name_plural = "Логи активности"
        ordering = ['-created_at']

    def __str__(self):
        if self.city:
            return f"{self.get_action_display()} — {self.city.name} ({self.created_at})"
        return f"{self.get_action_display()} — {self.created_at}"