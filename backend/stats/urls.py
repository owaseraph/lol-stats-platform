from django.urls import path
from . import views

app_name = "stats"

urlpatterns = [
    path("compare/<int:user_id>/", views.compare_stats_view, name="compare_stats"),
]