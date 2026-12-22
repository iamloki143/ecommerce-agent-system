
import requests
from getpass import getpass
from decimal import Decimal

BASE_URL = "http://127.0.0.1:8000"

# Order created by the previous checkout test.
ORDER_ID = 1

results = []


def test(name, condition, details=""):
    status = "PASS" if condition else "FAIL"
    results.append((name, condition))

    print(f"[{status}] {name}")

    if details:
        print(f"       {details}")


def login(email, password):

    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    if response.status_code != 200:
        raise Exception(f"Login failed: {response.text}")

    return {
        "Authorization": (
            f"Bearer {response.json()['access_token']}"
        )
    }


def main():

    print("\n========== PAYMENT API TESTING ==========\n")

    email = input("Enter login email: ").strip()
    password = getpass("Enter password: ")

    headers = login(email, password)

    print("\nLogin successful.\n")

    # 1. Retrieve order
    order_response = requests.get(
        f"{BASE_URL}/orders/{ORDER_ID}",
        headers=headers
    )

    if order_response.status_code != 200:
        print("Order not found:", order_response.text)
        print("Update ORDER_ID to an order belonging to this user.")
        return

    order = order_response.json()

    test(
        "Retrieve existing order",
        order_response.status_code == 200
    )

    # 2. Create payment
    response = requests.post(
        f"{BASE_URL}/payments/orders/{ORDER_ID}",
        headers=headers,
        json={
            "payment_method": "UPI"
        }
    )

    test(
        "Create pending payment",
        response.status_code == 201,
        f"HTTP {response.status_code}"
    )

    if response.status_code != 201:
        print("Payment response:", response.text)
        return

    payment = response.json()
    payment_id = payment["id"]

    # 3. Verify payment status
    test(
        "Payment status is pending",
        payment["status"] == "pending"
    )

    # 4. Verify amount
    expected_amount = Decimal(str(order["total_amount"]))

    actual_amount = Decimal(str(payment["amount"]))

    test(
        "Payment amount matches order total",
        actual_amount == expected_amount,
        f"Expected: {expected_amount}, Received: {actual_amount}"
    )

    # 5. Verify payment method
    test(
        "Payment method stored correctly",
        payment["payment_method"] == "UPI"
    )

    # 6. Retrieve payment by ID
    response = requests.get(
        f"{BASE_URL}/payments/{payment_id}",
        headers=headers
    )

    test(
        "Retrieve payment by ID",
        response.status_code == 200
        and response.json()["id"] == payment_id
    )

    # 7. Retrieve payment history
    response = requests.get(
        f"{BASE_URL}/payments/",
        headers=headers
    )

    history = response.json() if response.status_code == 200 else []

    test(
        "Retrieve payment history",
        response.status_code == 200
        and any(p["id"] == payment_id for p in history)
    )

    # 8. Reject duplicate payment
    response = requests.post(
        f"{BASE_URL}/payments/orders/{ORDER_ID}",
        headers=headers,
        json={
            "payment_method": "UPI"
        }
    )

    test(
        "Reject duplicate pending payment",
        response.status_code == 409,
        f"HTTP {response.status_code}"
    )

    # 9. Reject nonexistent order
    response = requests.post(
        f"{BASE_URL}/payments/orders/999999",
        headers=headers,
        json={
            "payment_method": "UPI"
        }
    )

    test(
        "Reject nonexistent order",
        response.status_code == 404,
        f"HTTP {response.status_code}"
    )

    # 10. Reject unauthenticated access
    response = requests.get(
        f"{BASE_URL}/payments/{payment_id}"
    )

    test(
        "Reject unauthenticated payment access",
        response.status_code == 401,
        f"HTTP {response.status_code}"
    )

    # 11. Reject another customer's access
    other_email = input(
        "\nEnter another customer's email: "
    ).strip()

    other_password = getpass("Enter their password: ")

    try:

        other_headers = login(
            other_email,
            other_password
        )

        response = requests.get(
            f"{BASE_URL}/payments/{payment_id}",
            headers=other_headers
        )

        test(
            "Other customer cannot access payment",
            response.status_code == 404,
            f"HTTP {response.status_code}"
        )

    except Exception as error:

        test(
            "Other customer login",
            False,
            str(error)
        )

    # Final summary
    passed = sum(
        1 for _, success in results if success
    )

    failed = len(results) - passed

    print("\n========== FINAL TEST SUMMARY ==========")
    print(f"Total tests : {len(results)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    if failed == 0:
        print("\nAll Payment API tests passed!")
    else:
        print("\nSome tests failed. Review the output.")

    print("========================================")


if __name__ == "__main__":
    main()
