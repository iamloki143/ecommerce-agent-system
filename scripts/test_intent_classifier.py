
import sys
from pathlib import Path

# Add the project root to Python's import path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.orchestration.intent_classifier import classify_intent


test_messages = [
    "Where is my order?",
    "How many laptops are available?",
    "My payment failed.",
    "Track my shipment.",
    "I want a refund.",
    "I received a damaged laptop and want my money back.",
    "Cancel my order.",
    "Hello, how are you?"
]


for message in test_messages:
    result = classify_intent(message)

    print(f"\nCustomer: {message}")
    print(f"Detected intents: {result}")
