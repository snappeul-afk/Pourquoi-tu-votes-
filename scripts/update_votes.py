import json
from datetime import datetime, timezone
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

LIVE_FILE = DATA_DIR / "votes_live.json"
DISSONANCES_FILE = DATA_DIR / "dissonances.json"

SOURCES = {
    "assemblee": "https://www.assemblee-nationale.fr/dyn/17/scrutins",
    "senat": "https://www.senat.fr/scrutin-public/",
    "parlement_europeen": "https://www.europarl.europa.eu/plenary/fr/votes.html",
    "data_gouv": "https://www.data.gouv.fr/",
}


def check_source_reachable(url: str) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PourquoiTuVotes-Updater/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return 200 <= resp.status < 400
    except Exception:
        return False


def load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def main() -> None:
    dissonances = load_json(DISSONANCES_FILE, {"votes": {}, "reps": {}})
    existing_live = load_json(LIVE_FILE, {"votes": [], "reps": []})

    status = {name: check_source_reachable(url) for name, url in SOURCES.items()}

    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "sources_status": status,
        "votes": existing_live.get("votes", []),
        "reps": existing_live.get("reps", []),
        "dissonances": dissonances,
    }

    LIVE_FILE.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print("Mise à jour terminée :", payload["updated_at"])


if __name__ == "__main__":
    main()
