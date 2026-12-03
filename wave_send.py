"""Load an optional, per-user monitor output from outside the distribution."""
import importlib.util
import os
from pathlib import Path


def local_monitor_output():
    path = Path(os.environ["LOCALAPPDATA"]) / "GuitarDesk/local/monitor_output.py"
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("guitar_desk_local_output", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.MonitorOutput()
