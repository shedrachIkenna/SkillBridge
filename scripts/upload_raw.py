"""Upload local raw Adzuna files to the Unity Catalog volume workspace.skillbridge.raw."""
import sys
from pathlib import Path

from databricks.sdk import WorkspaceClient
from databricks.sdk.errors import NotFound
from databricks.sdk.service.catalog import VolumeType
from dotenv import load_dotenv

CATALOG, SCHEMA, VOLUME = "workspace", "skillbridge", "raw"
VOLUME_PATH = f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}"


def ensure_volume(w: WorkspaceClient) -> None:
    """Create the managed volume if it does not exist."""
    try:
        w.volumes.read(f"{CATALOG}.{SCHEMA}.{VOLUME}")
    except NotFound:
        w.volumes.create(CATALOG, SCHEMA, VOLUME, VolumeType.MANAGED)
        print("created volume", VOLUME_PATH)


def main() -> None:
    load_dotenv()
    w = WorkspaceClient()
    ensure_volume(w)
    for local in map(Path, sys.argv[1:]):
        with local.open("rb") as f:
            w.files.upload(f"{VOLUME_PATH}/{local.name}", f, overwrite=True)
        print("uploaded", local.name)
    print("in volume:", [e.name for e in w.files.list_directory_contents(VOLUME_PATH)])


if __name__ == "__main__":
    main()