
import sys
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
# 2. IMPORT RAG SYNCHRONIZATION
# --------------------------------------------------

from backend.app.rag.vector_store import sync_knowledge_base


# --------------------------------------------------
# 3. BUILD KNOWLEDGE BASE
# --------------------------------------------------

def main():

    print("=" * 50)
    print(" TECHSTORE RAG KNOWLEDGE BASE BUILDER")
    print("=" * 50)

    print("\nStarting knowledge base synchronization...\n")

    try:

        result = sync_knowledge_base()

        print("\n========== SYNCHRONIZATION REPORT ==========")

        print(f"New documents added : {result['added']}")
        print(f"Documents updated   : {result['updated']}")
        print(f"Documents deleted   : {result['deleted']}")
        print(f"Documents unchanged : {result['unchanged']}")

        if result["errors"]:

            print("\nErrors encountered:")

            for error in result["errors"]:

                print(f"\nSource: {error['source']}")
                print(f"Error : {error['error']}")

        else:

            print("\nNo synchronization errors.")

        print("\nKnowledge base synchronization finished.")

    except Exception as error:

        print("\nKnowledge base synchronization failed.")
        print(f"Error: {error}")

        raise

    print("=" * 50)


# --------------------------------------------------
# 4. SCRIPT ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    main()
