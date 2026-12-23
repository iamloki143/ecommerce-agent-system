
"""
TECHSTORE - COMPLETE BACKEND INTEGRATION TEST RUNNER

Tests:
1. Application imports and startup
2. PostgreSQL connection and model registration
3. JWT authentication and authorization
4. Existing read-only CRUD API endpoints
5. RAG retrieval and policy validation
6. Multi-agent orchestration
7. Conversation persistence and memory
8. Agent logging

Requirements:
- PostgreSQL running
- Ollama running
- Required Ollama models available
- ChromaDB knowledge base populated
- Existing registered test user

Run:
    python scripts/test_backend_full.py

Optional credentials:
    TECHSTORE_TEST_EMAIL
    TECHSTORE_TEST_PASSWORD
"""

import os
import sys
import traceback
from getpass import getpass
from pathlib import Path

from dotenv import load_dotenv


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")


# --------------------------------------------------
# 2. TEST RESULT TRACKING
# --------------------------------------------------

PASSED = []
FAILED = []
SKIPPED = []

ACCESS_TOKEN = None
REFRESH_TOKEN = None
CURRENT_USER = None
TEST_CONVERSATION_ID = None


def run_test(name, test_function):

    print("\n" + "=" * 65)
    print(f"TEST: {name}")
    print("=" * 65)

    try:
        result = test_function()

        if result is False:
            raise AssertionError("Test returned False")

        PASSED.append(name)
        print(f"PASS: {name}")

        return result

    except Exception as error:

        FAILED.append((name, str(error)))

        print(f"FAIL: {name}")
        print(f"Reason: {error}")

        traceback.print_exc()

        return None


def skip_test(name, reason):

    SKIPPED.append((name, reason))

    print(f"\nSKIP: {name}")
    print(f"Reason: {reason}")


# --------------------------------------------------
# 3. APPLICATION IMPORTS AND STARTUP
# --------------------------------------------------

def test_application_imports():

    global app

    from backend.app.main import app as fastapi_app

    app = fastapi_app

    assert app is not None

    assert app.title == "TechStore API"

    # Read registered routes from FastAPI's generated OpenAPI schema.
    paths = set(app.openapi()["paths"].keys())

    required_paths = [
        "/",
        "/auth/login",
        "/auth/register",
        "/auth/me",
        "/categories/",
        "/products/",
        "/inventory/",
        "/orders/",
        "/payments/",
        "/shipments/",
        "/conversations/",
        "/agent-logs/",
    ]

    missing = [
        path
        for path in required_paths
        if path not in paths
    ]

    if missing:
        raise AssertionError(
            f"Missing API routes: {missing}"
        )

    print(f"Registered API routes: {len(paths)}")

    return True


def test_database_connection():

    from sqlalchemy import inspect, text

    from backend.app.db.session import engine

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT 1")
        ).scalar_one()

        assert result == 1

    print("PostgreSQL connection successful.")

    inspector = inspect(engine)

    existing_tables = set(
        inspector.get_table_names()
    )

    expected_tables = {
        "users",
        "categories",
        "products",
        "inventory",
        "carts",
        "cart_items",
        "orders",
        "order_items",
        "payments",
        "shipments",
        "conversations",
        "conversation_messages",
        "agent_logs",
        "approval_requests",
        "refresh_tokens",
    }

    missing_tables = expected_tables - existing_tables

    if missing_tables:
        raise AssertionError(
            f"Missing database tables: {missing_tables}"
        )

    print(f"Database tables found: {len(existing_tables)}")

    return True


def test_model_registration():

    from backend.app.db.session import Base

    # Import the model package to register all models.
    import backend.app.models

    registered_tables = set(
        Base.metadata.tables.keys()
    )

    expected_tables = {
        "users",
        "categories",
        "products",
        "inventory",
        "carts",
        "cart_items",
        "orders",
        "order_items",
        "payments",
        "shipments",
        "conversations",
        "conversation_messages",
        "agent_logs",
        "approval_requests",
        "refresh_tokens",
    }

    missing = expected_tables - registered_tables

    if missing:
        raise AssertionError(
            f"Models not registered: {missing}"
        )

    print("All expected SQLAlchemy models are registered.")

    return True


# --------------------------------------------------
# 4. JWT SECURITY TEST
# --------------------------------------------------

def test_jwt_security():

    from backend.app.core.security import (
        create_access_token,
        decode_access_token,
    )

    token = create_access_token(
        data={
            "sub": "999999",
            "role": "customer",
        }
    )

    payload = decode_access_token(token)

    assert payload["sub"] == "999999"

    assert payload["role"] == "customer"

    assert "exp" in payload

    print("JWT creation and decoding successful.")

    return True


# --------------------------------------------------
# 5. AUTHENTICATION THROUGH FASTAPI
# --------------------------------------------------

def authenticate_test_user(client):

    global ACCESS_TOKEN
    global REFRESH_TOKEN
    global CURRENT_USER

    email = os.getenv("TECHSTORE_TEST_EMAIL")

    password = os.getenv("TECHSTORE_TEST_PASSWORD")

    if not email:
        email = input(
            "\nEnter your existing TechStore test-user email: "
        ).strip()

    if not password:
        password = getpass(
            "Enter your test-user password: "
        )

    if not email or not password:
        raise ValueError(
            "Test-user credentials cannot be empty."
        )

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        }
    )

    assert response.status_code == 200, (
        f"Login failed: {response.text}"
    )

    token_data = response.json()

    ACCESS_TOKEN = token_data["access_token"]

    REFRESH_TOKEN = token_data["refresh_token"]

    assert ACCESS_TOKEN

    assert REFRESH_TOKEN

    print("Login successful.")

    # Verify authenticated user information.

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {ACCESS_TOKEN}"
        }
    )

    assert response.status_code == 200, response.text

    CURRENT_USER = response.json()

    print(
        f"Authenticated user: {CURRENT_USER['username']}"
    )

    print(
        f"User role: {CURRENT_USER['role']}"
    )

    return True


def test_refresh_token(client):

    global ACCESS_TOKEN
    global REFRESH_TOKEN

    response = client.post(
        "/auth/refresh",
        json={
            "refresh_token": REFRESH_TOKEN
        }
    )

    assert response.status_code == 200, (
        f"Refresh failed: {response.text}"
    )

    data = response.json()

    assert data.get("access_token")

    assert data.get("refresh_token")

    ACCESS_TOKEN = data["access_token"]

    REFRESH_TOKEN = data["refresh_token"]

    print("Refresh token rotation successful.")

    return True


def test_role_authorization(client):

    role = CURRENT_USER["role"]

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }

    admin_response = client.get(
        "/auth/admin-test",
        headers=headers
    )

    support_response = client.get(
        "/auth/support-test",
        headers=headers
    )

    if role == "admin":

        assert admin_response.status_code == 200

        assert support_response.status_code == 200

    elif role == "support":

        assert admin_response.status_code == 403

        assert support_response.status_code == 200

    else:

        assert admin_response.status_code == 403

        assert support_response.status_code == 403

    print("Role-based authorization behaves correctly.")

    return True


# --------------------------------------------------
# 6. EXISTING CRUD API READ TESTS
# --------------------------------------------------

def test_business_api_endpoints(client):

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }

    endpoints = [
        "/categories/",
        "/products/",
        "/inventory/",
        "/orders/",
        "/payments/",
        "/shipments/",
    ]

    for endpoint in endpoints:

        response = client.get(
            endpoint,
            headers=headers
        )

        assert response.status_code == 200, (
            f"{endpoint} returned "
            f"{response.status_code}: {response.text}"
        )

        assert isinstance(
            response.json(),
            list
        ), (
            f"{endpoint} did not return a list."
        )

        print(
            f"  {endpoint}: HTTP {response.status_code}"
        )

    return True


def test_cart_api(client):

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }

    response = client.get(
        "/cart/",
        headers=headers
    )

    assert response.status_code == 200, (
        f"Cart API failed: {response.text}"
    )

    assert isinstance(response.json(), dict)

    print("Cart retrieval successful.")

    print(
        "Note: The existing get_cart service may create "
        "an active cart if one does not exist."
    )

    return True


# --------------------------------------------------
# 7. RAG AND POLICY VALIDATION
# --------------------------------------------------

def test_policy_validation():

    from backend.app.rag.policy_validator import (
        validate_policy,
    )

    # Return policy

    return_result = validate_policy(
        "return",
        days_after_delivery=5
    )

    assert return_result["status"] == "evaluated"

    assert return_result["eligible_by_time"] is True

    # Return outside allowed window

    expired_return = validate_policy(
        "return",
        days_after_delivery=10
    )

    assert expired_return["eligible_by_time"] is False

    # Damage policy

    damage_result = validate_policy(
        "damage",
        hours_after_delivery=24
    )

    assert damage_result["within_reporting_window"] is True

    # Damage outside reporting window

    late_damage = validate_policy(
        "damage",
        hours_after_delivery=72
    )

    assert late_damage["within_reporting_window"] is False

    assert "does not specify automatic rejection" in (
        late_damage["message"]
    )

    # Cancellation policy

    cancellation_result = validate_policy(
        "cancellation",
        order_status="processing"
    )

    assert cancellation_result["status"] == "requires_review"

    assert cancellation_result["eligible"] is None

    # Refund information

    refund_result = validate_policy("refund")

    assert refund_result["status"] == "information"

    assert refund_result["fixed_processing_time"] is None

    print("Return policy validation passed.")
    print("Damage policy validation passed.")
    print("Cancellation policy validation passed.")
    print("Refund policy validation passed.")

    return True


def test_rag_retrieval():

    from backend.app.rag.rag_pipeline import (
        retrieve_documents,
    )

    documents = retrieve_documents(
        "TechStore return and refund policy",
        k=3
    )

    if not documents:
        raise AssertionError(
            "RAG returned no documents. "
            "Check ChromaDB indexing and knowledge-base data."
        )

    print(f"Retrieved documents: {len(documents)}")

    for index, document in enumerate(documents, start=1):

        source = document.metadata.get(
            "source",
            "Unknown"
        )

        assert document.page_content.strip()

        print(f"  Document {index}: {source}")

    return True


# --------------------------------------------------
# 8. CONVERSATION AND MULTI-AGENT TEST
# --------------------------------------------------

def test_conversation_and_agents(client):

    global TEST_CONVERSATION_ID

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }

    # Create a conversation.

    response = client.post(
        "/conversations/",
        json={
            "subject": "Automated backend integration test"
        },
        headers=headers
    )

    assert response.status_code == 201, (
        f"Conversation creation failed: {response.text}"
    )

    conversation = response.json()

    TEST_CONVERSATION_ID = conversation["id"]

    print(
        f"Created test conversation: {TEST_CONVERSATION_ID}"
    )

    # Send a real request through the multi-agent system.

    response = client.post(
        f"/conversations/{TEST_CONVERSATION_ID}/messages",
        json={
            "content": (
                "What is the TechStore return policy? "
                "Please explain the return time window."
            )
        },
        headers=headers
    )

    assert response.status_code == 200, (
        f"Agent orchestration failed: {response.text}"
    )

    result = response.json()

    assert result["conversation_id"] == TEST_CONVERSATION_ID

    assert result["customer_message"]["content"]

    assert result["assistant_message"]["content"]

    orchestration = result["orchestration_result"]

    assert orchestration.get("selected_agents") is not None

    assert orchestration.get("agent_results") is not None

    assert orchestration.get("manager_assessment")

    assert orchestration.get("final_response")

    print("Multi-agent orchestration completed.")

    print(
        "Selected agents:",
        orchestration["selected_agents"]
    )

    print(
        "Final response:",
        orchestration["final_response"][:300]
    )

    return True


# --------------------------------------------------
# 9. CONVERSATION MEMORY AND PERSISTENCE
# --------------------------------------------------

def test_conversation_persistence(client):

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }

    assert TEST_CONVERSATION_ID is not None

    response = client.get(
        f"/conversations/{TEST_CONVERSATION_ID}/messages",
        headers=headers
    )

    assert response.status_code == 200, response.text

    messages = response.json()

    assert len(messages) >= 2

    sender_types = {
        message["sender_type"]
        for message in messages
    }

    assert "customer" in sender_types

    assert "assistant" in sender_types

    print(f"Persisted messages: {len(messages)}")

    # Check conversation ownership and retrieval.

    response = client.get(
        f"/conversations/{TEST_CONVERSATION_ID}",
        headers=headers
    )

    assert response.status_code == 200

    assert (
        response.json()["id"] == TEST_CONVERSATION_ID
    )

    # Check memory service directly.

    from backend.app.db.session import SessionLocal

    from backend.app.services.conversation_memory import (
        build_conversation_memory,
    )

    db = SessionLocal()

    try:

        memory = build_conversation_memory(
            db=db,
            user_id=CURRENT_USER["id"],
            conversation_id=TEST_CONVERSATION_ID,
            limit=10
        )

        assert memory

        assert "Customer:" in memory

        print("Conversation memory retrieval successful.")

    finally:
        db.close()

    return True


# --------------------------------------------------
# 10. AGENT LOGGING TEST
# --------------------------------------------------

def test_agent_logging(client):

    from backend.app.db.session import SessionLocal

    from backend.app.models.agent_log import AgentLog

    assert TEST_CONVERSATION_ID is not None

    db = SessionLocal()

    try:

        logs = (
            db.query(AgentLog)
            .filter(
                AgentLog.conversation_id == TEST_CONVERSATION_ID
            )
            .order_by(AgentLog.id.asc())
            .all()
        )

        if not logs:
            raise AssertionError(
                "No agent logs were stored for the test conversation."
            )

        print(f"Agent log records found: {len(logs)}")

        for log in logs:

            print(
                f"  {log.agent_name}: {log.status}"
            )

    finally:
        db.close()

    # Test the Agent Logs API.
    # It should be accessible only to admin/support.

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }

    response = client.get(
        "/agent-logs/",
        headers=headers
    )

    role = CURRENT_USER["role"]

    if role in ("admin", "support"):

        assert response.status_code == 200, (
            f"Agent Logs API failed: {response.text}"
        )

    else:

        assert response.status_code == 403, (
            "Customer unexpectedly received access to agent logs."
        )

    print("Agent log persistence and role protection passed.")

    return True


# --------------------------------------------------
# 11. APPLICATION STARTUP AND COMPLETE TEST RUN
# --------------------------------------------------

def main():

    global ACCESS_TOKEN
    global REFRESH_TOKEN

    print("\n")
    print("#" * 65)
    print(" TECHSTORE COMPLETE BACKEND INTEGRATION TEST")
    print("#" * 65)

    # Stage 1: Imports and configuration.

    run_test(
        "FastAPI application imports and route registration",
        test_application_imports
    )

    if "app" not in globals():
        print("\nCannot continue without application imports.")
        return

    # Stage 2: Database.

    run_test(
        "PostgreSQL database connection and tables",
        test_database_connection
    )

    run_test(
        "SQLAlchemy model registration",
        test_model_registration
    )

    # Stage 3: JWT.

    run_test(
        "JWT creation and decoding",
        test_jwt_security
    )

    # Stage 4 onwards: FastAPI tests.

    try:

        from fastapi.testclient import TestClient

        with TestClient(app) as client:

            run_test(
                "Application startup and root endpoint",
                lambda: (
                    client.get("/").status_code == 200
                )
            )

            run_test(
                "OpenAPI documentation",
                lambda: (
                    client.get("/openapi.json").status_code == 200
                )
            )

            auth_result = run_test(
                "Customer login and JWT authentication",
                lambda: authenticate_test_user(client)
            )

            if auth_result:

                run_test(
                    "Refresh token rotation",
                    lambda: test_refresh_token(client)
                )

                run_test(
                    "Role-based authorization",
                    lambda: test_role_authorization(client)
                )

                run_test(
                    "Existing business API read operations",
                    lambda: test_business_api_endpoints(client)
                )

                run_test(
                    "Cart API retrieval",
                    lambda: test_cart_api(client)
                )

                run_test(
                    "Policy validation",
                    test_policy_validation
                )

                run_test(
                    "RAG document retrieval",
                    test_rag_retrieval
                )

                agent_result = run_test(
                    "Multi-agent orchestration",
                    lambda: test_conversation_and_agents(client)
                )

                if agent_result:

                    run_test(
                        "Conversation persistence and memory",
                        lambda: test_conversation_persistence(client)
                    )

                    run_test(
                        "Agent logging and API authorization",
                        lambda: test_agent_logging(client)
                    )

                else:

                    skip_test(
                        "Conversation persistence and memory",
                        "Multi-agent conversation request failed."
                    )

                    skip_test(
                        "Agent logging",
                        "Multi-agent execution did not complete."
                    )

            else:

                skip_test(
                    "Authenticated API tests",
                    "Test-user login failed."
                )

    except Exception as error:

        FAILED.append(
            ("FastAPI TestClient execution", str(error))
        )

        print("\nFastAPI test execution failed:")
        print(error)

        traceback.print_exc()

    # --------------------------------------------------
    # FINAL REPORT
    # --------------------------------------------------

    print("\n\n")
    print("#" * 65)
    print(" TECHSTORE BACKEND TEST REPORT")
    print("#" * 65)

    print(f"\nPASSED:  {len(PASSED)}")
    print(f"FAILED:  {len(FAILED)}")
    print(f"SKIPPED: {len(SKIPPED)}")

    if PASSED:

        print("\nSUCCESSFUL TESTS:")

        for name in PASSED:
            print(f"  [PASS] {name}")

    if FAILED:

        print("\nFAILED TESTS:")

        for name, reason in FAILED:
            print(f"  [FAIL] {name}")
            print(f"         {reason}")

    if SKIPPED:

        print("\nSKIPPED TESTS:")

        for name, reason in SKIPPED:
            print(f"  [SKIP] {name}")
            print(f"         {reason}")

    print("\n" + "#" * 65)

    if FAILED:
        print("RESULT: BACKEND TESTING FAILED")
        print("Fix the reported errors before proceeding.")

    elif SKIPPED:
        print("RESULT: PARTIAL SUCCESS")
        print("Some tests were skipped.")

    else:
        print("RESULT: ALL TESTS PASSED")

    print("#" * 65)


if __name__ == "__main__":
    main()
