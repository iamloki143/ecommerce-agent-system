
from datetime import timedelta
from typing import Any


# --------------------------------------------------
# 1. POLICY CONFIGURATION
# --------------------------------------------------

RETURN_WINDOW_DAYS = 7
DAMAGE_REPORTING_WINDOW_HOURS = 48


# --------------------------------------------------
# 2. VALIDATE RETURN TIME WINDOW
# --------------------------------------------------

def validate_return_window(days_after_delivery: int) -> dict[str, Any]:
    """
    Checks whether a return request falls within
    the sample TechStore return window.

    Note: Being within the time window does not
    guarantee that the return will be approved.
    """

    if days_after_delivery < 0:
        return {
            "status": "invalid",
            "eligible_by_time": False,
            "message": "Days after delivery cannot be negative."
        }

    eligible = days_after_delivery <= RETURN_WINDOW_DAYS

    return {
        "status": "evaluated",
        "eligible_by_time": eligible,
        "days_after_delivery": days_after_delivery,
        "return_window_days": RETURN_WINDOW_DAYS,
        "message": (
            "The request is within the 7-day return window. "
            "Other eligibility conditions and approval still apply."
            if eligible
            else
            "The request is outside the 7-day return window."
        )
    }


# --------------------------------------------------
# 3. VALIDATE DAMAGE REPORTING TIME WINDOW
# --------------------------------------------------

def validate_damage_reporting_window(
    hours_after_delivery: int
) -> dict[str, Any]:
    """
    Checks whether a damaged product was reported
    within the sample policy's 48-hour reporting window.

    The policy says customers should report damage
    within 48 hours. Being outside this window does
    not automatically mean the claim is rejected.
    """

    if hours_after_delivery < 0:
        return {
            "status": "invalid",
            "within_reporting_window": False,
            "message": "Hours after delivery cannot be negative."
        }

    within_window = (
        hours_after_delivery <= DAMAGE_REPORTING_WINDOW_HOURS
    )

    return {
        "status": "evaluated",
        "within_reporting_window": within_window,
        "hours_after_delivery": hours_after_delivery,
        "reporting_window_hours": DAMAGE_REPORTING_WINDOW_HOURS,
        "message": (
            "The report is within the 48-hour reporting window."
            if within_window
            else
            "The report is outside the 48-hour reporting window. "
            "The policy does not specify automatic rejection."
        )
    }


# --------------------------------------------------
# 4. CANCELLATION POLICY VALIDATION
# --------------------------------------------------

def validate_cancellation_eligibility(
    order_status: str
) -> dict[str, Any]:
    """
    The sample cancellation policy states that eligibility
    depends on order status and fulfilment stage.

    It does not define exact eligibility rules for
    individual order statuses.

    Therefore, this function does not invent a decision.
    """

    if not order_status or not order_status.strip():
        return {
            "status": "insufficient_information",
            "eligible": None,
            "message": "Order status is required for evaluation."
        }

    return {
        "status": "requires_review",
        "eligible": None,
        "order_status": order_status,
        "message": (
            "Cancellation eligibility depends on the current "
            "order status and fulfilment stage. The policy does "
            "not define an automatic decision for this status. "
            "An authorized review is required."
        )
    }


# --------------------------------------------------
# 5. REFUND PROCESSING INFORMATION
# --------------------------------------------------

def validate_refund_processing_information() -> dict[str, Any]:
    """
    Returns the refund processing information supported
    by the sample TechStore refund policy.

    No fixed processing duration is defined.
    """

    return {
        "status": "information",
        "fixed_processing_time": None,
        "refund_method": "Original payment method, generally",
        "message": (
            "Approved refunds should generally be processed "
            "using the original payment method. Actual processing "
            "time depends on the payment provider."
        )
    }


# --------------------------------------------------
# 6. POLICY VALIDATION DISPATCHER
# --------------------------------------------------

def validate_policy(
    policy_type: str,
    **kwargs
) -> dict[str, Any]:
    """
    Central entry point for policy validation.

    Selects the appropriate validation function
    based on the requested policy type.
    """

    validators = {
        "return": validate_return_window,
        "damage": validate_damage_reporting_window,
        "cancellation": validate_cancellation_eligibility,
        "refund": validate_refund_processing_information,
    }

    validator = validators.get(policy_type.lower())

    if validator is None:
        return {
            "status": "unsupported",
            "message": f"Unsupported policy type: {policy_type}"
        }

    try:
        return validator(**kwargs)

    except TypeError as error:
        return {
            "status": "invalid_input",
            "message": str(error)
        }
