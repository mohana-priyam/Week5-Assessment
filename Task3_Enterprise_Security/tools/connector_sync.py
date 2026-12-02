import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = (
    PROJECT_ROOT
    / "Task3_Enterprise_Security"
    / "outputs"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SYNC_FILE = OUTPUT_DIR / "connector_sync.json"

SYNC_INTERVAL_MINUTES = 60


def load_sync_metadata():
    if SYNC_FILE.exists():
        with open(SYNC_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    return {
        "connector": "SharePoint Document Connector",
        "last_synced_at": None,
        "sync_interval_minutes": SYNC_INTERVAL_MINUTES,
        "status": "NOT_SYNCED"
    }


def save_sync_metadata(metadata):
    with open(SYNC_FILE, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)


def is_sync_required(metadata):
    last_synced_at = metadata.get("last_synced_at")

    if not last_synced_at:
        return True

    last_sync = datetime.fromisoformat(last_synced_at)

    if last_sync.tzinfo is None:
        last_sync = last_sync.replace(tzinfo=timezone.utc)

    next_sync = last_sync + timedelta(
        minutes=SYNC_INTERVAL_MINUTES
    )

    return datetime.now(timezone.utc) >= next_sync


def synchronize_connector():
    metadata = load_sync_metadata()

    print("ENTERPRISE CONNECTOR SYNC")
    print("=" * 50)
    print("Connector:", metadata["connector"])

    if not is_sync_required(metadata):
        print("Sync status: SKIPPED")
        print("Reason: Next scheduled sync is not due.")
        print("Last synced:", metadata["last_synced_at"])
        return

    current_time = datetime.now(timezone.utc).isoformat()

    metadata["last_synced_at"] = current_time
    metadata["sync_interval_minutes"] = SYNC_INTERVAL_MINUTES
    metadata["status"] = "SYNC_SIMULATED"

    save_sync_metadata(metadata)

    print("Sync status: SIMULATED SUCCESS")
    print("Last synced at:", current_time)
    print("Next sync interval: 60 minutes")
    print("Metadata saved:", SYNC_FILE)


if __name__ == "__main__":
    synchronize_connector()

