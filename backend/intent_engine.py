import os

# Tunable parameters (can be overridden via environment variables)
RATE_SCALE = float(os.getenv("INTENT_RATE_SCALE", "10.0"))        # events/sec that maps to strong rate signal
W_RATE = float(os.getenv("INTENT_W_RATE", "0.6"))                # weight for file-rate component
W_ENTROPY = float(os.getenv("INTENT_W_ENTROPY", "0.4"))          # weight for entropy component


def _clamp01(x):
    return max(0.0, min(1.0, x))


def calculate_risk(file_rate, entropy_change):
    """Return a risk score in [0,100] combining smoothed file rate and entropy change.

    - file_rate: events/sec (smoothed via EMA)
    - entropy_change: summed change across files (same as before)
    """
    # Normalize components to 0..1
    rate_component = _clamp01(file_rate / RATE_SCALE)
    entropy_component = _clamp01(entropy_change / 1.0)  # assume 1.0 is a large change

    score = W_RATE * rate_component + W_ENTROPY * entropy_component
    risk = int(max(0, min(100, round(score * 100))))
    return risk


