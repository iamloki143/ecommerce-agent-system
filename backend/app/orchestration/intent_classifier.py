
from typing import List


def classify_intent(message: str) -> List[str]:
    """
    Identifies the customer's intent using keyword matching.

    A single message can contain multiple intents.
    """

    message = message.lower().strip()

    intent_keywords = {
        "order": [
            "order", "orders", "purchase", "ordered"
        ],

        "inventory": [
            "stock", "available", "availability",
            "quantity", "product availability"
        ],

        "payment": [
            "payment", "paid", "transaction",
            "payment failed", "payment status"
        ],

        "delivery": [
            "delivery", "shipment", "tracking",
            "courier", "shipping status", "arrived"
        ],

        "policy": [
            "policy", "rules", "terms",
            "warranty", "return policy",
            "refund policy", "damage policy",
            "damaged", "defective", "broken",
            "faulty", "return"
        ],

        "refund": [
            "refund", "money back", "reimburse"
        ],

        "cancellation": [
            "cancel", "cancellation", "stop my order"
        ],
    }

    detected_intents = []

    for intent, keywords in intent_keywords.items():

        for keyword in keywords:

            if keyword in message:

                detected_intents.append(intent)

                break

    if not detected_intents:
        detected_intents.append("general")

    return detected_intents
