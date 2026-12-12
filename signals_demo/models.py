from django.db import models


class DemoItem(models.Model):
    name = models.CharField(max_length=120)
    mode = models.CharField(max_length=32, default='default')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name} ({self.mode})'


class SignalLog(models.Model):
    item_name = models.CharField(max_length=120)
    note = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.item_name}: {self.note}'
