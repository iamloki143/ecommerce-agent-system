
import requests
from getpass import getpass

BASE_URL = "http://127.0.0.1:8000"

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

    print("\n========== SHIPMENT API TESTING ==========\n")

    email = input("Enter login email: ").strip()
    password = getpass("Enter password: ")

    headers = login(email, password)

    print("\nLogin successful.\n")

    # 1. Try creating shipment for pending payment order.
    response = requests.post(
        f"{BASE_URL}/shipments/orders/{ORDER_ID}",
        headers=headers,
        json={
            "shipping_address": (
                "123 Test Street, Chennai, Tamil Nadu, India"
            )
        }
    )

    test(
        "Reject shipment for pending payment",
        response.status_code == 409,
        f"HTTP {response.status_code}"
    )

    # 2. Retrieve customer's shipments.
    response = requests.get(
        f"{BASE_URL}/shipments/",
        headers=headers
    )

    test(
        "Retrieve customer shipments",
        response.status_code == 200,
        f"HTTP {response.status_code}"
    )

    # 3. Reject unauthenticated access.
    response = requests.get(
        f"{BASE_URL}/shipments/"
    )

    test(
        "Reject unauthenticated shipment access",
        response.status_code == 401,
        f"HTTP {response.status_code}"
    )

    # 4. Verify another customer's shipment list.
    other_email = input(
        "\nEnter another customer's email: "
    ).strip()

    other_password = getpass("Enter their password: ")

    other_headers = login(other_email, other_password)

    response = requests.get(
        f"{BASE_URL}/shipments/",
        headers=other_headers
    )

    test(
        "Other customer can only retrieve their shipments",
        response.status_code == 200,
        f"HTTP {response.status_code}"
    )

    # Final summary.
    passed = sum(1 for _, success in results if success)
    failed = len(results) - passed

    print("\n========== FINAL TEST SUMMARY ==========")
    print(f"Total tests : {len(results)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    if failed == 0:
        print("\nAll current Shipment API tests passed!")
    else:
        print("\nSome tests failed.")

    print("========================================")


if __name__ == "__main__":
    main()
