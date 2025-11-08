from django import forms

class CSVUploadForm(forms.Form):
    file = forms.FileField(label="Dataset CSV", help_text="CSV with columns: crop_name, rainfall, temperature, fertilizer, soil_type, yield_value (optional)")

class PredictionForm(forms.Form):
    crop_name = forms.CharField(max_length=100)
    rainfall = forms.FloatField(min_value=0)
    temperature = forms.FloatField()
    fertilizer = forms.CharField(max_length=100)
    soil_type = forms.CharField(max_length=50)
