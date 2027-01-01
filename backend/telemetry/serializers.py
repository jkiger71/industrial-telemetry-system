from rest_framework import serializers
from .models import TestRun, TelemetryMetric
from .utils import pivot_run_metrics

class TelemetryMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = TelemetryMetric
        fields = ['id', 'timestamp', 'metric_name', 'value', 'unit', 'offset']


class TestRunListSerializer(serializers.ModelSerializer):
    reading_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = TestRun
        fields = [
            'id',
            'name',
            'scenario',
            'sample_rate',
            'started_at',
            'ended_at',
            'is_active',
            'reading_count',
        ]


class TestRunDetailSerializer(TestRunListSerializer):
    snapshots = serializers.SerializerMethodField()

    class Meta(TestRunListSerializer.Meta):
        fields = TestRunListSerializer.Meta.fields + ["snapshots"]

    def get_snapshots(self, obj):
        return pivot_run_metrics(obj)
