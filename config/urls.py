from django.urls import path
from core import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("datasets/", views.datasets, name="datasets"),
    path("models/", views.models_page, name="models"),
    path("predict/", views.predict, name="predict"),
    path("analytics/", views.analytics, name="analytics"),
    path("api/datasets/upload/", views.upload_dataset, name="upload_dataset"),
    path("api/models/train/", views.train_model, name="train_model"),
    path("api/predict/", views.predict_api, name="predict_api"),
]
