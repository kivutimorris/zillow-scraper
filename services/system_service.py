import os
import platform
import time
import sys

try:
    import psutil
except ImportError:
    psutil = None


PROCESS_STARTED_AT = time.monotonic()


def get_system_info():
    logical_cores = os.cpu_count()

    physical_cores = None
    memory = {
        "available": False,
        "total_bytes": None,
        "available_bytes": None
    }

    if psutil is not None:
        physical_cores = psutil.cpu_count(logical=False)

        virtual_memory = psutil.virtual_memory()

        memory = {
            "available": True,
            "total_bytes": virtual_memory.total,
            "available_bytes": virtual_memory.available
        }

    return {
        "status": "available",
        "api": {
            "version": "1.0.0",
            "api_version": "v1",
            "uptime_seconds": int(
                time.monotonic() - PROCESS_STARTED_AT
            )
        },
        "software": {
            "platform": platform.system(),
            "python_version": platform.python_version()
        },
        "hardware": {
            "cpu_cores": {
                "logical": logical_cores,
                "physical": physical_cores
            },
            "memory": memory
        }
    }
