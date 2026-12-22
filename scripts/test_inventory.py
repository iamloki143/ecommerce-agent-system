
import requests
import getpass

BASE_URL = "http://127.0.0.1:8000"

print("\n========== TECHSTORE INVENTORY TESTS ==========\n")

# --------------------------------------------------
# 1. ADMIN LOGIN
# --------------------------------------------------

email = input("Admin Email: ")
password = getpass.getpass("Password: ")

response = requests.post(
    f"{BASE_URL}/auth/login",
    json={"email": email, "password": password}
)

if response.status_code != 200:
    print("LOGIN FAILED:", response.status_code, response.text)
    input("\nPress Enter to close...")
    raise SystemExit(1)

token = response.json()["access_token"]

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

print("\n[PASS] Admin login successful")


# --------------------------------------------------
# 2. HELPER FUNCTION
# --------------------------------------------------

results = []

def run_test(name, method, endpoint, expected, data=None):

    url = BASE_URL + endpoint

    try:
        response = requests.request(
            method,
            url,
            headers=headers,
            json=data,
            timeout=15
        )

        passed = response.status_code == expected

        status = "PASS" if passed else "FAIL"

        print(f"\n[{status}] {name}")
        print(f"Expected: {expected} | Actual: {response.status_code}")

        try:
            print("Response:", response.json())
        except ValueError:
            print("Response:", response.text or "(empty)")

        results.append((name, passed))

        return response

    except requests.RequestException as error:
        print(f"\n[FAIL] {name}: {error}")
        results.append((name, False))
        return None


# --------------------------------------------------
# 3. CREATE TEST PRODUCT
# --------------------------------------------------

product_response = requests.post(
    f"{BASE_URL}/products/",
    headers=headers,
    json={
        "name": "Inventory Test Laptop",
        "sku": "INV-LAP-003",
        "price": "60000.00",
        "brand": "Lenovo",
        "category_id": 3
    },
    timeout=15
)

if product_response.status_code != 201:
    print("\n[FAIL] Test product creation")
    print(product_response.status_code, product_response.text)
    input("\nPress Enter to close...")
    raise SystemExit(1)

product_id = product_response.json()["id"]

print(f"\n[PASS] Test product created. Product ID: {product_id}")


# --------------------------------------------------
# 4. CREATE INVENTORY
# --------------------------------------------------

run_test(
    "Create inventory",
    "POST",
    "/inventory/",
    201,
    {
        "product_id": product_id,
        "quantity": 100,
        "reserved_quantity": 15
    }
)


# --------------------------------------------------
# 5. LIST INVENTORY
# --------------------------------------------------

run_test(
    "List inventory",
    "GET",
    "/inventory/",
    200
)


# --------------------------------------------------
# 6. GET INVENTORY BY PRODUCT ID
# --------------------------------------------------

run_test(
    "Get inventory by product ID",
    "GET",
    f"/inventory/{product_id}",
    200
)


# --------------------------------------------------
# 7. UPDATE INVENTORY
# --------------------------------------------------

run_test(
    "Update inventory",
    "PATCH",
    f"/inventory/{product_id}",
    200,
    {
        "quantity": 120,
        "reserved_quantity": 20
    }
)


# --------------------------------------------------
# 8. INVALID RESERVATION
# --------------------------------------------------

run_test(
    "Reserved quantity above total stock",
    "PATCH",
    f"/inventory/{product_id}",
    422,
    {
        "quantity": 50,
        "reserved_quantity": 80
    }
)


# --------------------------------------------------
# 9. DUPLICATE INVENTORY
# --------------------------------------------------

run_test(
    "Duplicate inventory",
    "POST",
    "/inventory/",
    409,
    {
        "product_id": product_id,
        "quantity": 50,
        "reserved_quantity": 0
    }
)


# --------------------------------------------------
# 10. INVALID PRODUCT ID
# --------------------------------------------------

run_test(
    "Invalid product ID",
    "POST",
    "/inventory/",
    404,
    {
        "product_id": 99999,
        "quantity": 50,
        "reserved_quantity": 0
    }
)


# --------------------------------------------------
# 11. NEGATIVE QUANTITY
# --------------------------------------------------

run_test(
    "Negative quantity validation",
    "POST",
    "/inventory/",
    422,
    {
        "product_id": product_id,
        "quantity": -10,
        "reserved_quantity": 0
    }
)


# --------------------------------------------------
# 12. FINAL SUMMARY
# --------------------------------------------------

print("\n\n========== TEST SUMMARY ==========\n")

passed = sum(1 for _, result in results if result)
failed = len(results) - passed

for name, result in results:
    print(f"[{'PASS' if result else 'FAIL'}] {name}")

print("\nTotal tests:", len(results))
print("Passed:", passed)
print("Failed:", failed)

print("\n==================================")

input("\nPress Enter to close...")
