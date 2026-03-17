import httpx
import time

BASE_URL = "http://127.0.0.1:8000/api/v1"

def test_recipe_management():
    print("--- Login ---")
    login_data = {"username": "admin", "password": "admin123"}
    with httpx.Client(base_url=BASE_URL) as client:
        resp = client.post("/auth/login", data=login_data)
        if resp.status_code != 200:
            print(f"Login FAILED: {resp.status_code}")
            print(resp.text)
            return
        token = resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        print("--- Creating Ingredient ---")
        ing_data = {
            "name": f"Mozzarella Cheese {int(time.time())}",
            "unit": "kg",
            "minimum_stock": 0.5
        }
        resp = client.post("/inventory/ingredients/", json=ing_data, headers=headers)
        ingredient = resp.json()
        ingredient_id = ingredient["id"]
        print(f"Ingredient Created: {ingredient['name']} (ID: {ingredient_id})")

        print("--- Refilling Stock (1.0 kg) ---")
        refill_data = {"change": 1.0, "reason": "INITIAL REFILL"}
        client.post(f"/inventory/stock/transaction", params={"ingredient_id": ingredient_id}, json=refill_data, headers=headers)

        print("--- Creating Category & Menu Item ---")
        cat_resp = client.post("/menu/categories", json={"name": f"Pizza {int(time.time())}", "display_order": 1}, headers=headers)
        if cat_resp.status_code != 201:
            print(f"FAILED to create category: {cat_resp.status_code}")
            print(cat_resp.text)
            return
        category_id = cat_resp.json()["id"]
        
        item_data = {
            "name": f"Margherita Pizza {int(time.time())}",
            "description": "Cheese pizza",
            "base_price": 12.0,
            "category_id": category_id
        }
        item_resp = client.post("/menu/items", json=item_data, headers=headers)
        if item_resp.status_code != 201:
            print(f"FAILED to create menu item: {item_resp.status_code}")
            print(item_resp.text)
            return
        menu_item = item_resp.json()
        menu_item_id = menu_item["id"]
        print(f"Menu Item Created: {menu_item['name']} (ID: {menu_item_id})")

        print("--- Linking Ingredient to Recipe (0.2 kg per pizza) ---")
        recipe_link = {
            "ingredient_id": ingredient_id,
            "quantity_required": 0.2
        }
        resp = client.post(f"/menu/{menu_item_id}/recipe", json=recipe_link, headers=headers)
        if resp.status_code != 201:
            print(f"FAILED to link recipe: {resp.status_code}")
            print(resp.text)
            return
        print(f"Recipe Linked Successfully.")

        print("--- Creating Order & Paying (Triggering Stock Deduction) ---")
        # 1. Create table
        table_resp = client.post("/tables", json={"table_number": f"R-{int(time.time())}", "capacity": 4}, headers=headers)
        if table_resp.status_code != 201:
            print(f"FAILED to create table: {table_resp.status_code}")
            print(table_resp.text)
            return
        table_id = table_resp.json()["id"]
        
        # 2. Create order
        order_data = {
            "table_id": table_id,
            "items": [{"menu_item_id": menu_item_id, "quantity": 2}] # 2 pizzas
        }
        order_resp = client.post("/orders", json=order_data, headers=headers)
        if order_resp.status_code != 201:
            print(f"FAILED to create order: {order_resp.status_code}")
            print(order_resp.text)
            return
        order_id = order_resp.json()["id"]
        
        # 3. Process payment (Settles invoice -> Paid -> Deduct Stock)
        # First generate invoice
        inv_resp = client.post(f"/orders/{order_id}/invoice", headers=headers)
        invoice_id = inv_resp.json()["id"]
        total = inv_resp.json()["total"]
        
        # Pay full amount
        payment_data = {
            "invoice_id": invoice_id,
            "payment_method": "CASH",
            "amount": total
        }
        client.post("/payments/", json=payment_data, headers=headers)
        print("Payment Processed. Stock should be deducted.")

        print("--- Verifying Stock Deduction ---")
        # 2 pizzas * 0.2 kg = 0.4 kg deduction. 1.0 - 0.4 = 0.6 kg remaining.
        resp = client.get("/inventory/ingredients/", headers=headers)
        ingredients = resp.json()
        target = next(i for i in ingredients if i["id"] == ingredient_id)
        current_stock = target["stock"]["quantity"]
        print(f"Current Stock: {current_stock} (Expected: 0.6)")
        
        if abs(current_stock - 0.6) < 0.001:
            print("SUCCESS: Stock deduction calculated accurately via recipe!")
        else:
            print("FAILURE: Stock deduction mismatch.")

if __name__ == "__main__":
    test_recipe_management()
