from rest_framework import serializers
from .models import DeviceConfig

class WifiProvisionSerializer(serializers.Serializer):
    ssid = serializers.CharField(max_length=64, trim_whitespace=False)
    password = serializers.CharField(max_length=128, write_only=True, allow_blank=True)

class DeviceConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeviceConfig
        fields = [
            'id', 'source_mode', 'sample_rate',
            'temp_offset', 'rpm_offset', 'humidity_offset', 'light_offset',
            'temp_min', 'temp_max',
            'rpm_min', 'rpm_max',
            'humidity_min', 'humidity_max',
            'light_min', 'light_max',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        # Use incoming value if provided (for PATCH), otherwise fall back to existing instance value
        pairs = [
            ('temp_min', 'temp_max', 'Temperature'),
            ('rpm_min', 'rpm_max', 'RPM'),
            ('humidity_min', 'humidity_max', 'Humidity'),
            ('light_min', 'light_max', 'Ambient Light'),
        ]

        for min_field, max_field, label in pairs:
            min_val = attrs.get(min_field, getattr(self.instance, min_field, None))
            max_val = attrs.get(max_field, getattr(self.instance, max_field, None))
            if min_val is not None and max_val is not None and min_val >= max_val:
                raise serializers.ValidationError({
                    max_field: f"{label} max must be greater than min."
                })

        sample_rate = attrs.get('sample_rate', getattr(self.instance, 'sample_rate', None))
        if sample_rate is not None and sample_rate <= 0:
            raise serializers.ValidationError({
                'sample_rate': "Sample rate must be greater than 0 seconds."
            })

        return attrs
