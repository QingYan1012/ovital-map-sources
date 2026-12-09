"""OvitalMap (奥维互动地图) map source collector, deduplicator, live prober, and .ovmap publisher."""

from .models import MapSource, ProbeResult

__all__ = ["MapSource", "ProbeResult"]
__version__ = "1.0.0"
