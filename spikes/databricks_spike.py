"""Spike: connect to the Databricks workspace and list catalogs and endpoints"""

from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

def main() -> None: 
    load_dotenv()
    w = WorkspaceClient()

    me = w.current_user.me()
    print("authenticated:", me.active) 

    catalogs = [c.name for c in w.catalogs.list()]
    print("catalogs:", catalogs)

    endpoints = [e.name for e in w.serving_endpoints.list()]
    print("serving endpoints:", endpoints or "none yet")


if __name__ == "__main__":
    main() 