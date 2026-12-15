import json
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST
from . import mongo
from .services import parse_csv, train_random_forest, run_prediction

def context():
    datasets = mongo.all_items("datasets")
    # Give a first-time visitor a usable business dataset, even before MongoDB is configured.
    if not datasets:
        rows = []
        for i in range(40):
            leads, satisfaction = 35 + (i * 7) % 60, 60 + (i * 3) % 38
            rows.append({"marketing_spend": 1200 + i * 95, "qualified_leads": leads, "customer_satisfaction": satisfaction, "channel": ["Search", "Social", "Partner"][i % 3], "growth_outcome": "High" if leads + satisfaction / 2 > 78 else "Watch"})
        import pandas as pd
        frame = pd.DataFrame(rows)
        mongo.add("datasets", {"name": "Startup Growth Signals (Demo)", "columns": list(frame.columns), "rows": len(frame), "data": frame.to_json(orient="records"), "size": 0})
        datasets = mongo.all_items("datasets")
    models, predictions = mongo.all_items("models"), mongo.all_items("predictions")
    return {"datasets": datasets, "models": models, "predictions": predictions, "dataset_count": len(datasets), "model_count": len(models), "prediction_count": len(predictions)}

def dashboard(request): return render(request, "core/dashboard.html", context())
def datasets(request): return render(request, "core/datasets.html", context())
def models_page(request): return render(request, "core/models.html", context())
def predict(request): return render(request, "core/predict.html", context())
def analytics(request): return render(request, "core/analytics.html", context())

@require_POST
def upload_dataset(request):
    try:
        file = request.FILES["file"]
        frame = parse_csv(file)
        item = mongo.add("datasets", {"name": request.POST.get("name") or file.name, "columns": list(frame.columns), "rows": len(frame), "data": frame.to_json(orient="records"), "size": file.size})
        return JsonResponse({"ok": True, "dataset": item})
    except Exception as error: return JsonResponse({"ok": False, "error": str(error)}, status=400)

@require_POST
def train_model(request):
    try:
        payload = json.loads(request.body)
        dataset = next(x for x in mongo.all_items("datasets") if x["_id"] == payload["dataset_id"])
        import pandas as pd
        frame = pd.read_json(dataset["data"], orient="records")
        model = train_random_forest(frame, payload["target"], payload.get("name") or "Business Growth Forecaster")
        model["dataset_id"] = dataset["_id"]
        return JsonResponse({"ok": True, "model": mongo.add("models", model)})
    except Exception as error: return JsonResponse({"ok": False, "error": str(error)}, status=400)

@require_POST
def predict_api(request):
    try:
        payload = json.loads(request.body)
        model = next(x for x in mongo.all_items("models") if x["_id"] == payload["model_id"])
        value, confidence = run_prediction(model, payload["fields"])
        prediction = mongo.add("predictions", {"model_id": model["_id"], "model_name": model["name"], "value": value, "confidence": confidence})
        return JsonResponse({"ok": True, "prediction": prediction})
    except Exception as error: return JsonResponse({"ok": False, "error": str(error)}, status=400)
