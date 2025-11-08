from django.db import models
from django.contrib.auth.models import User


class DatasetInfo(models.Model):
    """Stores individual data records used for training/prediction."""
    CROP_MAX_LEN = 100
    SOIL_MAX_LEN = 50
    FERT_MAX_LEN = 100

    crop_name = models.CharField(max_length=CROP_MAX_LEN)
    rainfall = models.FloatField(help_text="Rainfall (mm)")
    temperature = models.FloatField(help_text="Temperature (°C)")
    fertilizer = models.CharField(max_length=FERT_MAX_LEN)
    soil_type = models.CharField(max_length=SOIL_MAX_LEN)
    yield_value = models.FloatField(null=True, blank=True, help_text="Historical yield value (optional)")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.crop_name} | {self.soil_type} | R:{self.rainfall} T:{self.temperature}"


class Prediction(models.Model):
    """Stores predictions for auditing and history."""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    crop_name = models.CharField(max_length=DatasetInfo.CROP_MAX_LEN)
    rainfall = models.FloatField()
    temperature = models.FloatField()
    fertilizer = models.CharField(max_length=DatasetInfo.FERT_MAX_LEN)
    soil_type = models.CharField(max_length=DatasetInfo.SOIL_MAX_LEN)

    predicted_yield = models.FloatField()
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self) -> str:
        return f"Pred: {self.crop_name} -> {self.predicted_yield:.2f}"
