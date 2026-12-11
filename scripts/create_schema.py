"""Create the unity Catalog schema for SkillBridge if it does not exist"""

from databricks.sdk import WorkspaceClient
from databricks.sdk.errors import NotFound
from dotenv import load_dotenv

CATALOG = "workspace"
SCHEMA = "skillbridge"

def ensure_schema(w: WorkspaceClient, catalog: str, schema: str) -> bool:
    "Create catalog.schema is missing and return True if it was created"
    try:
        w.schemas.get(full_name=f"{catalog}.{schema}")
        return False
    except NotFound:
        w.schemas.create(name=schema, catalog_name=catalog, comment="SkillBridge job ads, embeddings and models")
        return True

def main() -> None: 
    load_dotenv()
    w = WorkspaceClient()
    created = ensure_schema(w, CATALOG, SCHEMA)
    print(f"{CATALOG}.{SCHEMA}:", "created" if created else "already exists")
    print("schema in catalog:", [s.name for s in w.schemas.list(catalog_name=CATALOG)])


if __name__ == "__main__":
    main() 