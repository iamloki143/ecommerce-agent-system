
import sys
import signal
from pathlib import Path


# --------------------------------------------------
# 1. PROJECT PATH CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(PROJECT_ROOT)
)


# --------------------------------------------------
# 2. IMPORT RAG COMPONENTS
# --------------------------------------------------

from backend.app.rag.vector_store import sync_knowledge_base

from backend.app.rag.document_watcher import (
    start_document_watcher
)


# --------------------------------------------------
# 3. START KNOWLEDGE BASE MONITORING
# --------------------------------------------------

def main():

    print("=" * 55)
    print(" TECHSTORE KNOWLEDGE BASE WATCHER")
    print("=" * 55)

    print("\nPerforming initial knowledge base synchronization...")

    try:

        result = sync_knowledge_base()

        print("\nInitial synchronization completed.")

        print(f"Added     : {result['added']}")
        print(f"Updated   : {result['updated']}")
        print(f"Deleted   : {result['deleted']}")
        print(f"Unchanged : {result['unchanged']}")

        if result["errors"]:

            print("\nSynchronization errors:")

            for error in result["errors"]:
                print(error)

        print("\nStarting automatic document monitoring...")

        watcher = start_document_watcher()

        print("\nWatcher is running.")
        print("Press CTRL+C to stop monitoring.")

        # Keep the process alive.
        signal.pause()

    except KeyboardInterrupt:

        print("\nStopping knowledge base watcher...")

    finally:

        if "watcher" in locals():
            watcher.stop()

        print("Knowledge base watcher stopped.")


# --------------------------------------------------
# 4. SCRIPT ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    main()
