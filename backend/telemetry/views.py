import io
import zipfile
from django.db.models import Count
from django.http import HttpResponse
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import TestRun
from .serializers import TestRunListSerializer, TestRunDetailSerializer
from .utils import build_csv_string, safe_filename
import json
import os
import paho.mqtt.publish as publish
from django.core.cache import cache
from django.utils import timezone

class ScenarioChoicesView(APIView):
    def get(self, request):
        choices = [
            {"value": value, "text": label}
            for value, label in TestRun.Scenario.choices
        ]
        return Response(choices)
    
class TestRunListView(generics.ListCreateAPIView):

    serializer_class = TestRunListSerializer

    def get_queryset(self):
        queryset = TestRun.objects.annotate(reading_count=Count('metrics')).order_by('-started_at')

        scenario = self.request.query_params.get('scenario')
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        # filters
        if scenario:
            queryset = queryset.filter(scenario=scenario)
        if start_date:
            queryset = queryset.filter(started_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(started_at__date__lte=end_date)

        # Default to last 10 runs when no date range is specified
        if not start_date and not end_date:
            return queryset[:10]

        return queryset
    
    def perform_create(self, serializer):
        # Close any previously active run
        TestRun.objects.filter(is_active=True).update(
            is_active=False,
            ended_at=timezone.now()
        )
        run = serializer.save(is_active=True)

        # Cache active run ID for telemetry_bridge
        cache.set('active_test_run_id', run.id, timeout=None)

        # Notify run_simulator of the chosen scenario & sample rate
        broker_host = os.environ.get('MQTT_BROKER_HOST', 'mqtt-broker')
        try:
            publish.single(
                topic='telemetry/control',
                payload=json.dumps({
                    'run_id': run.id,
                    'scenario': run.scenario,
                    'sample_rate': run.sample_rate,
                    'is_active': True,
                }),
                hostname=broker_host,
                port=1883,
                retain=True,
            )
        except Exception as e:
            print(f'Warning: Failed to publish test run start to MQTT: {e}')    


class TestRunDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = TestRun.objects.prefetch_related('metrics')
    serializer_class = TestRunDetailSerializer

    def perform_update(self, serializer):
        run = serializer.save()
        if not run.is_active:
            if not run.ended_at:
                run.ended_at = timezone.now()
                run.save(update_fields=['ended_at'])

            if cache.get('active_test_run_id') == run.id:
                cache.delete('active_test_run_id')

            # Reset simulator back to 'normal' baseline when a run stops
            broker_host = os.environ.get('MQTT_BROKER_HOST', 'mqtt-broker')
            try:
                publish.single(
                    topic='telemetry/control',
                    payload=json.dumps({
                        'run_id': None,
                        'scenario': 'normal',
                        'is_active': False,
                    }),
                    hostname=broker_host,
                    port=1883,
                    retain=True,
                )
            except Exception as e:
                print(f'Warning: Failed to reset simulator to normal on MQTT: {e}')


class ExportTestRunsView(APIView):
    """
    Exports selected TestRun IDs as a single CSV (if 1 run) or a ZIP of CSVs (if >1 run).
    """
    def post(self, request):
        run_ids = request.data.get('run_ids', [])
        if not run_ids or not isinstance(run_ids, list):
            return Response(
                {'detail': 'Please provide a non-empty list of run_ids.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        runs = list(TestRun.objects.filter(id__in=run_ids).prefetch_related('metrics'))
        if not runs:
            return Response(
                {'detail': 'No matching test runs found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Single run 
        if len(runs) == 1:
            run = runs[0]
            response = HttpResponse(build_csv_string(run), content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="{safe_filename(run)}.csv"'
            return response

        # Multiple runs zip
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for run in runs:
                zip_file.writestr(f'{safe_filename(run)}.csv', build_csv_string(run))

        response = HttpResponse(zip_buffer.getvalue(), content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename="telemetry_runs.zip"'
        return response
