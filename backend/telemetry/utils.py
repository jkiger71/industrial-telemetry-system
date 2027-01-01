import csv
import io
from collections import defaultdict

def pivot_run_metrics(run):
    """
    Groups TelemetryMetric rows by timestamp into chronological snapshots
    with elapsed_seconds, and one key per sensor.
    """
    snapshots = defaultdict(dict)
    for m in run.metrics.all().order_by("timestamp"):
        snapshots[m.timestamp][m.metric_name] = m.value

    if not snapshots:
        return []

    sorted_timestamps = sorted(snapshots.keys())
    t0 = sorted_timestamps[0]

    rows = []
    for ts in sorted_timestamps:
        elapsed_sec = round((ts - t0).total_seconds(), 2)
        metrics = snapshots[ts]
        rows.append({
            "timestamp": ts.isoformat(),
            "elapsed_seconds": elapsed_sec,
            "temperature_c": metrics.get("temperature_c"),
            "motor_rpm": metrics.get("motor_rpm"),
            "humidity_pct": metrics.get("humidity_pct"),
            "ambient_light_pct": metrics.get("ambient_light_pct"),
        })
    return rows

def build_csv_string(run):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "timestamp",
        "elapsed_seconds",
        "temperature_c",
        "motor_rpm",
        "humidity_pct",
        "ambient_light_pct",
    ])
    for row in pivot_run_metrics(run):
        writer.writerow([
            row["timestamp"],
            row["elapsed_seconds"],
            row["temperature_c"] if row["temperature_c"] is not None else "",
            row["motor_rpm"] if row["motor_rpm"] is not None else "",
            row["humidity_pct"] if row["humidity_pct"] is not None else "",
            row["ambient_light_pct"] if row["ambient_light_pct"] is not None else "",
        ])
    return buf.getvalue()


def safe_filename(run):
    raw = run.name or f'run_{run.id}'
    return ''.join(c if c.isalnum() or c in ('-', '_') else '_' for c in raw)
