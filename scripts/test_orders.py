
import requests
from getpass import getpass
from decimal import Decimal

BASE_URL = "http://127.0.0.1:8000"

PRODUCT_ID = 3
QUANTITY = 2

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
        "Authorization": f"Bearer {response.json()['access_token']}"
    }


def main():

    print("\n========== ORDER API TESTING ==========\n")

    email = input("Enter login email: ").strip()
    password = getpass("Enter password: ")

    headers = login(email, password)

    print("\nLogin successful.\n")

    # 1. Get inventory before checkout
    inventory_response = requests.get(
        f"{BASE_URL}/inventory/{PRODUCT_ID}",
        headers=headers
    )

    if inventory_response.status_code != 200:
        print("Cannot retrieve inventory:", inventory_response.text)
        return

    inventory_before = inventory_response.json()
    reserved_before = inventory_before["reserved_quantity"]

    available_before = (
        inventory_before["quantity"] - reserved_before
    )

    test(
        "Inventory available before checkout",
        available_before >= QUANTITY,
        f"Available: {available_before}"
    )

    if available_before < QUANTITY:
        print("Not enough stock to run checkout tests.")
        return

    # 2. Add product to cart
    cart_response = requests.post(
        f"{BASE_URL}/cart/items",
        headers=headers,
        json={
            "product_id": PRODUCT_ID,
            "quantity": QUANTITY
        }
    )

    test(
        "Add product to cart",
        cart_response.status_code == 200,
        f"HTTP {cart_response.status_code}"
    )

    if cart_response.status_code != 200:
        print(cart_response.text)
        return

    # 3. Checkout
    checkout_response = requests.post(
        f"{BASE_URL}/orders/checkout",
        headers=headers
    )

    test(
        "Checkout successful",
        checkout_response.status_code == 201,
        f"HTTP {checkout_response.status_code}"
    )

    if checkout_response.status_code != 201:
        print("Checkout response:", checkout_response.text)
        return

    order = checkout_response.json()
    order_id = order["id"]

    # 4. Verify order details
    test(
        "Order number generated",
        bool(order["order_number"])
    )

    test(
        "Order status is pending",
        order["status"] == "pending"
    )

    test(
        "Correct order item quantity",
        len(order["items"]) == 1
        and order["items"][0]["quantity"] == QUANTITY
    )

    expected_total = (
        Decimal(order["items"][0]["unit_price"]) * QUANTITY
    )

    test(
        "Order total calculated correctly",
        Decimal(str(order["total_amount"])) == expected_total
    )

    # 5. Verify inventory reservation
    inventory_after_response = requests.get(
        f"{BASE_URL}/inventory/{PRODUCT_ID}",
        headers=headers
    )

    inventory_after = inventory_after_response.json()

    expected_reserved = reserved_before + QUANTITY

    test(
        "Inventory reservation updated",
        inventory_after["reserved_quantity"] == expected_reserved,
        f"Expected: {expected_reserved}, "
        f"Received: {inventory_after['reserved_quantity']}"
    )

    # 6. Retrieve order by ID
    response = requests.get(
        f"{BASE_URL}/orders/{order_id}",
        headers=headers
    )

    test(
        "Retrieve order by ID",
        response.status_code == 200
        and response.json()["id"] == order_id
    )

    # 7. Retrieve order history
    response = requests.get(
        f"{BASE_URL}/orders/",
        headers=headers
    )

    history = response.json() if response.status_code == 200 else []

    test(
        "Retrieve customer order history",
        response.status_code == 200
        and any(x["id"] == order_id for x in history)
    )

    # 8. Empty cart checkout
    response = requests.post(
        f"{BASE_URL}/orders/checkout",
        headers=headers
    )

    test(
        "Reject checkout of empty cart",
        response.status_code == 409,
        f"HTTP {response.status_code}"
    )

    # 9. Another user cannot access this order
    other_email = input(
        "\nEnter another customer's email for ownership test: "
    ).strip()

    other_password = getpass("Enter their password: ")

    try:
        other_headers = login(other_email, other_password)

        response = requests.get(
            f"{BASE_URL}/orders/{order_id}",
            headers=other_headers
        )

        test(
            "Other customer cannot access this order",
            response.status_code == 404,
            f"HTTP {response.status_code}"
        )

    except Exception as error:
        test(
            "Other customer login",
            False,
            str(error)
        )

    # 10. Final summary
    passed = sum(1 for _, success in results if success)
    failed = len(results) - passed

    print("\n========== FINAL TEST SUMMARY ==========")
    print(f"Total tests : {len(results)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    if failed == 0:
        print("\nAll Order API tests passed!")
    else:
        print("\nSome tests failed. Review the output.")

    print("========================================")


if __name__ == "__main__":
    main()
