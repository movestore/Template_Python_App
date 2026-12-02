import json
import os

ALERT_STATE_FILE_NAME = 'moveapps-alert-state.json'

# Alert raised during the current app run. `None` = no alert.
_alert_text: str | None = None


def reset() -> None:
    """Forgets any alert, so every app run starts without one."""
    global _alert_text
    _alert_text = None


def alert(text: str = '') -> None:
    """Raises the alert of this run. Calling it again replaces the text."""
    global _alert_text
    if not isinstance(text, str):
        raise TypeError(f'alert text must be a str, got {type(text).__name__}')
    _alert_text = text


def write(artifacts_dir: str) -> None:
    """
    Writes the alert state next to the app artifacts, so MoveApps can read it after the run.

    {"met": true, "text": "..."}  or  {"met": false}
    """
    state = {'met': False} if _alert_text is None else {'met': True, 'text': _alert_text}
    with open(os.path.join(artifacts_dir, ALERT_STATE_FILE_NAME), 'w') as state_file:
        json.dump(state, state_file)
