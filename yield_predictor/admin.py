from django.contrib import admin
from .models import DatasetInfo, Prediction


@admin.register(DatasetInfo)
class DatasetInfoAdmin(admin.ModelAdmin):
    list_display = ("crop_name", "soil_type", "rainfall", "temperature", "fertilizer", "yield_value", "created_at")
    list_filter = ("crop_name", "soil_type", "fertilizer")
    search_fields = ("crop_name", "soil_type", "fertilizer")


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ("crop_name", "soil_type", "rainfall", "temperature", "fertilizer", "predicted_yield", "date", "user")
    list_filter = ("crop_name", "soil_type", "fertilizer")
    search_fields = ("crop_name", "soil_type", "fertilizer")
