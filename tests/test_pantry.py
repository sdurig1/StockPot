def test_create_and_normalize_pantry_item(client):
    response = client.post(
        "/pantry/",
        json={
            "name": "  olive   oil ",
            "location": "spice rack",
            "quantity": 1.5,
            "unit": "bottle",
            "notes": "Extra virgin",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Olive Oil"
    assert data["location"] == "Spice Rack"
    assert data["quantity"] == 1.5
    assert data["updated_at"] is None


def test_duplicate_item_returns_409(client):
    client.post("/pantry/", json={"name": "Olive Oil", "quantity": 1.0})
    # Different casing and extra spaces should still collide after normalization
    response = client.post(
        "/pantry/", json={"name": "  olive oil  ", "quantity": 2.0})
    assert response.status_code == 409


def test_negative_quantity_returns_422(client):
    response = client.post("/pantry/", json={"name": "Milk", "quantity": -1.0})
    assert response.status_code == 422


def test_list_and_filter_pantry_items(client):
    client.post("/pantry/", json={"name": "Milk",
                "location": "Fridge", "quantity": 1})
    client.post("/pantry/", json={"name": "Rice",
                "location": "Pantry", "quantity": 5})

    all_res = client.get("/pantry/")
    assert all_res.status_code == 200
    assert len(all_res.json()) == 2

    fridge_res = client.get("/pantry/?location=fridge")
    assert fridge_res.status_code == 200
    items = fridge_res.json()
    assert len(items) == 1
    assert items[0]["name"] == "Milk"


def test_patch_pantry_item_and_reject_null(client):
    created = client.post(
        "/pantry/", json={"name": "Eggs", "location": "Fridge", "quantity": 12}
    ).json()
    item_id = created["id"]

    # Partial update works
    patch_res = client.patch(f"/pantry/{item_id}", json={"quantity": 6})
    assert patch_res.status_code == 200
    assert patch_res.json()["quantity"] == 6.0
    assert patch_res.json()["location"] == "Fridge"

    # Explicit null on required field is rejected
    null_res = client.patch(f"/pantry/{item_id}", json={"name": None})
    assert null_res.status_code == 422


def test_delete_pantry_item(client):
    created = client.post(
        "/pantry/", json={"name": "Butter", "quantity": 2}).json()
    item_id = created["id"]

    del_res = client.delete(f"/pantry/{item_id}")
    assert del_res.status_code == 204

    get_res = client.get(f"/pantry/{item_id}")
    assert get_res.status_code == 404
