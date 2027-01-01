from django.urls import path
from .views import TestRunListView, TestRunDetailView, ExportTestRunsView, ScenarioChoicesView

urlpatterns = [
    path('runs/', TestRunListView.as_view(), name='test-run-list'),
    path('runs/<int:pk>/', TestRunDetailView.as_view(), name='test-run-detail'),
    path('export-csv/', ExportTestRunsView.as_view(), name='test-run-export'),
    path('scenarios/', ScenarioChoicesView.as_view(), name='scenario-choices'),
]
