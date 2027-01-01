from django.db import models
from django.utils import timezone

class TestRun(models.Model):
    class Scenario(models.TextChoices):
        NORMAL = 'normal', 'Normal Operation (Baseline)'
        THERMAL_RUNAWAY = 'thermal_runaway', 'Thermal Runaway / Overheat Spike'
        HIGH_FREQUENCY = 'high_frequency', 'High-Frequency Vibration / RPM Surge'
        SENSOR_DRIFT = 'sensor_drift', 'Sensor Drift / Calibration Offset'

    name = models.CharField(max_length=100, blank=True)
    scenario = models.CharField(
        max_length=32,
        choices=Scenario.choices,
        default=Scenario.NORMAL
    )
    sample_rate = models.FloatField(default=1.5)
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.name:
            label = self.Scenario(self.scenario).label
            self.name = f"{label} ({self.started_at.strftime('%Y-%m-%d %H:%M')})"
        super().save(*args, **kwargs)


class TelemetryMetric(models.Model):

    test_run = models.ForeignKey(
        TestRun,
        on_delete=models.CASCADE,
        related_name='metrics',
        null=True,
        blank=True
    )

    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    
    metric_name = models.CharField(max_length=64, db_index=True)
    
    value = models.FloatField()
    
    unit = models.CharField(max_length=16, blank=True, null=True) 
    offset = models.FloatField(default=0.0) 

    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Telemetry Metric"
        verbose_name_plural = "Telemetry Metrics"

    def __str__(self):
        return f"[{self.timestamp.strftime('%H:%M:%S')}] {self.metric_name}: {self.value} {self.unit or ''}"
