from django.db import models

class DeviceConfig(models.Model):
    class SourceMode(models.TextChoices):
        HARDWARE = 'HARDWARE', 'Hardware'
        SIMULATOR = 'SIMULATOR', 'Simulator'

    source_mode = models.CharField(
        max_length=16,
        choices=SourceMode.choices,
        default=SourceMode.SIMULATOR
    )
    sample_rate = models.FloatField(default=1.5)

    # Offsets
    temp_offset = models.FloatField(default=0.0)
    rpm_offset = models.FloatField(default=0.0)
    humidity_offset = models.FloatField(default=0.0)
    light_offset = models.FloatField(default=0.0)

    # Thresholds (explicit min/max FloatFields)
    temp_min = models.FloatField(default=15.0)
    temp_max = models.FloatField(default=80.0)
    rpm_min = models.FloatField(default=500.0)
    rpm_max = models.FloatField(default=3500.0)
    humidity_min = models.FloatField(default=20.0)
    humidity_max = models.FloatField(default=70.0)
    light_min = models.FloatField(default=10.0)
    light_max = models.FloatField(default=90.0)

    def is_anomaly(self, temp: float, rpm: float, humidity: float, light: float) -> bool:
        return not (
            (self.temp_min <= temp <= self.temp_max)
            and (self.rpm_min <= rpm <= self.rpm_max)
            and (self.humidity_min <= humidity <= self.humidity_max)
            and (self.light_min <= light <= self.light_max)
        )


