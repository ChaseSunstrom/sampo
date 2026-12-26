"""T-10567. A run can opt into stricter settings for its explicit SAMPO_TASK.

The existing task registry is keyed by id alone. It never supplies authority to
spend more, run more autonomously, change model routes or write machine settings.
"""
import json

from sampo import core
from sampo.knobs import layers


def task_values():
    """A bounded snapshot of one task file, without recursively invoking machine adapters."""
    task = core.env_get("SAMPO_TASK")
    if not task or not layers._TASK.fullmatch(task):
        return {}
    try:
        with core.open_regular(layers._config("task", task + ".json")) as f:
            raw = f.read((1 << 20) + 1)
        values = json.loads(raw) if len(raw) <= 1 << 20 else None
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, RecursionError):
        values = None
    if not isinstance(values, dict):
        raise layers.Refused("cannot read the task settings")
    return values
