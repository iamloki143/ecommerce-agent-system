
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
# 2. IMPORT RAG PIPELINE
# --------------------------------------------------

from backend.app.rag.rag_pipeline import ask_policy_question


# --------------------------------------------------
# 3. INTERACTIVE RAG TESTING
# --------------------------------------------------

def main():

    print("=" * 55)
    print(" TECHSTORE RAG POLICY ASSISTANT")
    print("=" * 55)

    print("\nAsk questions about TechStore policies.")
    print("Type 'exit' to quit.")

    while True:

        question = input(
            "\nCustomer Question: "
        ).strip()

        if question.lower() == "exit":
            print("\nClosing RAG assistant.")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:

            result = ask_policy_question(question)

            print("\n========== RAG RESPONSE ==========")

            print("\nAnswer:")
            print(result["answer"])

            print("\nSource Documents:")

            if result["sources"]:

                for source in result["sources"]:
                    print(f"- {source}")

            else:

                print("No source documents found.")

            if result.get("validation"):

                print("\nPolicy Validation:")
                print(result["validation"])

            print("\n==================================")

        except Exception as error:

            print("\nUnable to process your question.")
            print(f"Error: {error}")


# --------------------------------------------------
# 4. SCRIPT ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    main()
