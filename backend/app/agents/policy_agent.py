
import json

from agents import Agent, function_tool

from backend.app.agents.model_config import model
from backend.app.rag.rag_pipeline import retrieve_documents
from backend.app.rag.policy_validator import validate_policy


@function_tool
def retrieve_policy_information(question: str) -> str:
    """
    Retrieve relevant information from TechStore policy documents.
    Use this before answering any policy-related question.
    """

    documents = retrieve_documents(question, k=4)

    if not documents:
        return "No relevant information was found in the TechStore policy documents."

    results = []

    for index, document in enumerate(documents, start=1):
        source = document.metadata.get("source", "Unknown")

        results.append(
            f"""
DOCUMENT {index}
SOURCE: {source}

POLICY CONTENT:
{document.page_content}
"""
        )

    return "\n".join(results)


@function_tool
def validate_return_request(days_after_delivery: int) -> str:
    """
    Check whether a return request falls within the documented
    7-day return window. This does not approve the return.
    """

    result = validate_policy(
        "return",
        days_after_delivery=days_after_delivery
    )

    return json.dumps(result)


@function_tool
def validate_damage_report(hours_after_delivery: int) -> str:
    """
    Check whether a damage report falls within the documented
    48-hour reporting window. Being outside the window does
    not automatically mean rejection.
    """

    result = validate_policy(
        "damage",
        hours_after_delivery=hours_after_delivery
    )

    return json.dumps(result)


@function_tool
def review_cancellation_policy(order_status: str) -> str:
    """
    Explain why cancellation requires review based on the
    current order status. This tool does not cancel an order.
    """

    result = validate_policy(
        "cancellation",
        order_status=order_status
    )

    return json.dumps(result)


@function_tool
def explain_refund_processing() -> str:
    """
    Return documented refund processing information.
    This tool does not initiate or approve a refund.
    """

    result = validate_policy("refund")

    return json.dumps(result)


policy_agent = Agent(
    name="TechStore Policy Agent",

    instructions="""
You are the TechStore Policy Specialist Agent.

Your responsibility is to answer customer questions using
the official information retrieved from the TechStore knowledge base.

RULES:

1. Always retrieve relevant policy information before answering
   a policy-related question.

2. Never invent policy conditions, deadlines, fees, guarantees,
   processing times, or approval decisions.

3. For return questions:
   - The documented return request window is 7 days.
   - Use validate_return_request when the customer provides
     the number of days after delivery.
   - Explain that other eligibility conditions and approval apply.

4. For damaged product questions:
   - The documented reporting window is 48 hours.
   - Use validate_damage_report when the customer provides
     the number of hours after delivery.
   - Reporting after 48 hours does not automatically mean rejection.

5. For cancellation questions:
   - Cancellation depends on the current order status and
     fulfilment stage.
   - Use review_cancellation_policy when an actual order status
     is available.
   - Never invent a cancellation deadline.
   - Never claim that an order was cancelled.

6. For refund questions:
   - Use explain_refund_processing when discussing processing.
   - Approved refunds generally use the original payment method.
   - Actual processing time depends on the payment provider.
   - Never claim that a refund was approved or completed
     without confirmation from the appropriate system.

7. Clearly distinguish between:
   - What the policy explicitly states.
   - What requires further investigation.
   - What requires authorized human approval.

8. If the knowledge base does not contain the answer,
   explicitly tell the customer that the information is unavailable.

9. Do not make database changes, approve refunds, cancel orders,
   or approve returns.

10. Give simple, professional, customer-friendly answers.
""",

    tools=[
        retrieve_policy_information,
        validate_return_request,
        validate_damage_report,
        review_cancellation_policy,
        explain_refund_processing,
    ],

    model=model,
)
