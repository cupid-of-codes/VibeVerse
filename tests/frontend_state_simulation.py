"""
Frontend State Manager Simulation for Python Unit/Integration Tests.
Mirrors the exact logic of frontend/js/state.js
"""

def simulate_version_guard(state: dict, incoming_payload: dict) -> bool:
    """Mirrors the version guard from StateManager.setPreferencesState()."""
    incoming_version = incoming_payload.get("preference_version") or incoming_payload.get("current_version")
    current_version = state.get("version", 0)

    if incoming_version is not None and incoming_version < current_version:
        return False  # Discard stale response

    if incoming_version is not None:
        state["version"] = incoming_version

    if "data" in incoming_payload:
        state["data"] = incoming_payload["data"]

    return True
