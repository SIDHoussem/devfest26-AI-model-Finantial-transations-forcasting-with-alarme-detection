"""Classify observed positive deviations against a published forecast."""

from datetime import timedelta
from math import isfinite, nan

import pandas as pd

from app.model_runtime import KEY

LEVELS = {"NORMAL": 0, "WARNING": 1, "HIGH": 2, "CRITICAL": 3}
STREAM = ["bank_id", "channel", "horizon_hours"]


def _finite(value):
    return pd.notna(value) and isfinite(value)


def _decision(actual, forecast, p99, residual_std, consecutive_anomalies):
    if not (_finite(actual) and _finite(forecast)):
        return "NORMAL", nan, nan

    residual = actual - forecast
    deviation = (residual / forecast) * 100 if forecast > 0 else nan
    z_score = residual / residual_std if _finite(residual_std) and residual_std > 0 else nan

    if (_finite(p99) and actual > p99) or z_score > 3:
        return "CRITICAL", deviation, z_score
    if deviation > 30 and consecutive_anomalies >= 2:
        return "HIGH", deviation, z_score
    if deviation > 30 or z_score > 2:
        return "WARNING", deviation, z_score
    return "NORMAL", deviation, z_score


def detect_anomaly(actual, forecast, p99, residual_std, consecutive_anomalies):
    """Return the level with the current hour included in the anomaly streak."""
    return _decision(actual, forecast, p99, residual_std, consecutive_anomalies)[0]


def observed_anomaly_rows(forecasts, observed):
    """Evaluate each bank, channel and horizon in hourly order."""
    frame = forecasts.merge(observed[KEY + ["tx_count"]], on=KEY, validate="many_to_one")
    order = [*STREAM, "timestamp_hour"]
    if frame.duplicated(order).any():
        raise ValueError("Use one forecast per bank, channel, horizon and hour.")
    frame = frame.sort_values(order).reset_index(drop=True)
    if "residual_std" not in frame:
        frame["residual_std"] = nan

    levels, streaks, deviations, z_scores = [], [], [], []
    streak = 0
    previous_stream, previous_hour = None, None
    for row in frame.itertuples(index=False):
        stream = (row.bank_id, row.channel, row.horizon_hours)
        if stream != previous_stream or row.timestamp_hour - previous_hour != timedelta(hours=1):
            streak = 0
        level, deviation, z_score = _decision(row.tx_count, row.tx_p50, row.tx_p99, row.residual_std, streak + 1)
        streak = streak + 1 if level != "NORMAL" else 0
        levels.append(level)
        streaks.append(streak)
        deviations.append(deviation)
        z_scores.append(z_score)
        previous_stream, previous_hour = stream, row.timestamp_hour

    return frame.assign(anomaly_level=levels, consecutive_anomalies=streaks,
                        deviation_pct=deviations, residual_z_score=z_scores)
