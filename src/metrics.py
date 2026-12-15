"""Small in-process operational metrics."""

_request_count = 0
_total_latency = 0.0


def record_request():
    """Record one completed or attempted request."""
    global _request_count
    _request_count += 1


def record_latency(seconds: float):
    """Record request latency in seconds."""
    global _total_latency
    if seconds < 0:
        raise ValueError("latency cannot be negative")
    _total_latency += seconds


def get_metrics():
    """Return request count and average latency."""
    average_latency = (
        round(_total_latency / _request_count, 10)
        if _request_count > 0
        else 0.0
    )
    return {
        "request_count": _request_count,
        "average_latency": average_latency,
    }
