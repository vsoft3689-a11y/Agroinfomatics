from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpResponse
from .forms import CSVUploadForm, PredictionForm
from .models import DatasetInfo, Prediction
from . import ml
from accounts.forms import EmailSignUpForm
import io
import base64
import pandas as pd
import matplotlib

# Use non-GUI backend for server-side plot rendering
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def home(request):
    return render(request, 'index.html')


def upload_data(request):
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            f = form.cleaned_data['file']
            try:
                df = pd.read_csv(f)
            except Exception as e:
                messages.error(request, f"Failed to read CSV: {e}")
                return render(request, 'upload.html', {"form": form})

            required_cols = {"crop_name", "rainfall", "temperature", "fertilizer", "soil_type"}
            missing = required_cols - set(df.columns)
            if missing:
                messages.error(request, f"CSV missing required columns: {', '.join(sorted(missing))}")
                return render(request, 'upload.html', {"form": form})

            # Optional target for supervised training
            has_target = "yield_value" in df.columns

            records = []
            for _, row in df.iterrows():
                try:
                    records.append(
                        DatasetInfo(
                            crop_name=str(row["crop_name"]),
                            rainfall=float(row["rainfall"]),
                            temperature=float(row["temperature"]),
                            fertilizer=str(row["fertilizer"]),
                            soil_type=str(row["soil_type"]),
                            yield_value=float(row["yield_value"]) if has_target and pd.notna(row.get("yield_value")) else None,
                        )
                    )
                except Exception:
                    # Skip bad rows silently; could log for admin
                    continue

            if not records:
                messages.warning(request, "No valid rows to import.")
            else:
                DatasetInfo.objects.bulk_create(records, batch_size=1000)
                messages.success(request, f"Imported {len(records)} records successfully.")

            return redirect('upload_data')
    else:
        form = CSVUploadForm()
    return render(request, 'upload.html', {"form": form})


def train_model(request):
    # Prepare DataFrame from stored DatasetInfo
    qs = DatasetInfo.objects.all().values(
        'crop_name', 'rainfall', 'temperature', 'fertilizer', 'soil_type', 'yield_value'
    )
    df = pd.DataFrame(qs)
    metrics = None
    if not df.empty and df['yield_value'].notna().any():
        try:
            metrics = ml.train_model_from_dataframe(df)
            messages.success(request, "Model trained and saved successfully.")
        except Exception as e:
            messages.error(request, f"Training failed: {e}")
    else:
        messages.info(request, "Add data with 'yield_value' to train the model.")
    return render(request, 'train.html', {"metrics": metrics})


def predict(request):
    result = None
    result_quintals = None
    result_tons = None
    if request.method == 'POST':
        form = PredictionForm(request.POST)
        if form.is_valid():
            payload = form.cleaned_data
            try:
                pred = ml.predict_single(payload)
                result = pred
                # Treat model output as quintals per acre; also compute tons per acre
                result_quintals = pred
                try:
                    result_tons = pred / 10.0
                except Exception:
                    result_tons = None
                Prediction.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    crop_name=payload['crop_name'],
                    rainfall=payload['rainfall'],
                    temperature=payload['temperature'],
                    fertilizer=payload['fertilizer'],
                    soil_type=payload['soil_type'],
                    predicted_yield=pred,
                )
                messages.success(request, "Prediction computed successfully.")
            except FileNotFoundError:
                messages.error(request, "Model not found. Please train the model first.")
            except Exception as e:
                messages.error(request, f"Prediction failed: {e}")
    else:
        form = PredictionForm()
    return render(request, 'predict.html', {"form": form, "result": result, "result_quintals": result_quintals, "result_tons": result_tons})


def visualize(request):
    # Simple visualization: last 20 predictions
    preds = list(Prediction.objects.order_by('-date')[:20])
    chart_uri = None
    if preds:
        try:
            fig, ax = plt.subplots(figsize=(8, 4))
            x = list(range(len(preds)))[::-1]
            y = [p.predicted_yield for p in reversed(preds)]
            ax.plot(x, y, marker='o', color='#198754')
            ax.set_title('Recent Predictions')
            ax.set_xlabel('Prediction # (most recent on right)')
            ax.set_ylabel('Predicted Yield')
            fig.tight_layout()
            buf = io.BytesIO()
            fig.savefig(buf, format='png')
            plt.close(fig)
            buf.seek(0)
            chart_uri = 'data:image/png;base64,' + base64.b64encode(buf.read()).decode('utf-8')
        except Exception as e:
            messages.error(request, f"Visualization failed: {e}")

    return render(request, 'visualize.html', {"chart_uri": chart_uri, "has_data": bool(preds)})


def signup(request):
    if request.method == 'POST':
        form = EmailSignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created. You can now log in.")
            return redirect('login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = EmailSignUpForm()
    return render(request, 'signup.html', {"form": form})


def about(request):
    return render(request, 'about.html')


@login_required
def history(request):
    # Show only the current user's predictions
    records = Prediction.objects.filter(user=request.user).order_by('-date')
    return render(request, 'history.html', {"records": records})


@login_required
def export_history_csv(request):
    # Export only the current user's predictions as CSV
    records = Prediction.objects.filter(user=request.user).order_by('-date')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="prediction_history.csv"'
    # Write header
    response.write('date,crop_name,rainfall,temperature,fertilizer,soil_type,predicted_yield\n')
    for r in records:
        response.write(f'{r.date.isoformat()},{r.crop_name},{r.rainfall},{r.temperature},{r.fertilizer},{r.soil_type},{r.predicted_yield}\n')
    return response
