
import requests
from getpass import getpass
from decimal import Decimal

BASE_URL = "http://127.0.0.1:8000"

PRODUCT_ID = 3
AVAILABLE_STOCK = 100

results = []


def test(name, condition, details=""):
    status = "PASS" if condition else "FAIL"
    results.append((name, condition))

    print(f"[{status}] {name}")

    if details:
        print(f"       {details}")


def main():

    print("\n========== CART API TESTING ==========\n")

    email = input("Enter login email: ").strip()
    password = getpass("Enter password: ")

    # --------------------------------
    # 1. Authentication
    # --------------------------------

    login_response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    if login_response.status_code != 200:
        print("Login failed:", login_response.text)
        return

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    print("\nLogin successful.\n")

    # --------------------------------
    # 2. Unauthenticated access
    # --------------------------------

    response = requests.get(f"{BASE_URL}/cart/")

    test(
        "Unauthenticated cart access rejected",
        response.status_code == 401,
        f"HTTP {response.status_code}"
    )

    # --------------------------------
    # 3. Clean previous test data
    # --------------------------------

    response = requests.get(
        f"{BASE_URL}/cart/",
        headers=headers
    )

    if response.status_code != 200:
        print("Could not retrieve cart:", response.text)
        return

    cart = response.json()

    for item in cart["items"]:
        if item["product_id"] == PRODUCT_ID:
            requests.delete(
                f"{BASE_URL}/cart/items/{item['id']}",
                headers=headers
            )

    # --------------------------------
    # 4. Add product to cart
    # --------------------------------

    response = requests.post(
        f"{BASE_URL}/cart/items",
        headers=headers,
        json={
            "product_id": PRODUCT_ID,
            "quantity": 2
        }
    )

    test(
        "Add product to cart",
        response.status_code == 200,
        f"HTTP {response.status_code}"
    )

    cart = response.json() if response.status_code == 200 else {}

    item = next(
        (
            item for item in cart.get("items", [])
            if item["product_id"] == PRODUCT_ID
        ),
        None
    )

    test(
        "Initial quantity is 2",
        item is not None and item["quantity"] == 2
    )

    # --------------------------------
    # 5. Verify subtotal
    # --------------------------------

    if item:
        expected_subtotal = Decimal(item["unit_price"]) * 2

        test(
            "Subtotal calculated correctly",
            Decimal(str(cart["subtotal"])) == expected_subtotal,
            f"Expected {expected_subtotal}, received {cart['subtotal']}"
        )

    # --------------------------------
    # 6. Add same product again
    # --------------------------------

    response = requests.post(
        f"{BASE_URL}/cart/items",
        headers=headers,
        json={
            "product_id": PRODUCT_ID,
            "quantity": 3
        }
    )

    cart = response.json() if response.status_code == 200 else {}

    item = next(
        (
            item for item in cart.get("items", [])
            if item["product_id"] == PRODUCT_ID
        ),
        None
    )

    test(
        "Adding existing product increases quantity",
        response.status_code == 200
        and item is not None
        and item["quantity"] == 5
    )

    # --------------------------------
    # 7. Update quantity
    # --------------------------------

    item_id = item["id"] if item else None

    if item_id:

        response = requests.patch(
            f"{BASE_URL}/cart/items/{item_id}",
            headers=headers,
            json={"quantity": 4}
        )

        cart = response.json() if response.status_code == 200 else {}

        updated_item = next(
            (
                x for x in cart.get("items", [])
                if x["id"] == item_id
            ),
            None
        )

        test(
            "Update cart item quantity",
            response.status_code == 200
            and updated_item is not None
            and updated_item["quantity"] == 4
        )

        # --------------------------------
        # 8. Exceed available stock
        # --------------------------------

        response = requests.patch(
            f"{BASE_URL}/cart/items/{item_id}",
            headers=headers,
            json={"quantity": AVAILABLE_STOCK + 1}
        )

        test(
            "Reject quantity exceeding available stock",
            response.status_code == 409,
            f"HTTP {response.status_code}"
        )

        # --------------------------------
        # 9. Invalid product
        # --------------------------------

        response = requests.post(
            f"{BASE_URL}/cart/items",
            headers=headers,
            json={
                "product_id": 999999,
                "quantity": 1
            }
        )

        test(
            "Reject invalid product",
            response.status_code == 404,
            f"HTTP {response.status_code}"
        )

        # --------------------------------
        # 10. Remove cart item
        # --------------------------------

        response = requests.delete(
            f"{BASE_URL}/cart/items/{item_id}",
            headers=headers
        )

        test(
            "Remove cart item",
            response.status_code == 204,
            f"HTTP {response.status_code}"
        )

        # --------------------------------
        # 11. Verify empty cart
        # --------------------------------

        response = requests.get(
            f"{BASE_URL}/cart/",
            headers=headers
        )

        empty_cart = (
            response.status_code == 200
            and len(response.json()["items"]) == 0
        )

        test(
            "Cart is empty after item removal",
            empty_cart
        )

    else:
        test("Remaining cart tests", False, "Initial cart item was not created")

    # --------------------------------
    # FINAL SUMMARY
    # --------------------------------

    passed = sum(1 for _, success in results if success)
    failed = len(results) - passed

    print("\n========== FINAL TEST SUMMARY ==========")
    print(f"Total tests : {len(results)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    if failed == 0:
        print("\nAll Cart API tests passed!")
    else:
        print("\nSome tests failed. Review the output above.")

    print("========================================")


if __name__ == "__main__":
    main()
