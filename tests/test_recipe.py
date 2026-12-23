def test_create_and_normalize_recipe_with_ingredients(client):
    response = client.post(
        "/recipes/",
        json={
            "name": "  pasta   marinara ",
            "instructions": "Boil pasta and simmer sauce.",
            "servings": 4,
            "source_url": "https://example.com",
            "ingredients": [
                {"name": "  spaghetti ", "quantity": 1.0, "unit": "lb"},
                {"name": "olive oil", "quantity": 2.0, "unit": "tbsp"},
            ],
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Pasta Marinara"
    assert data["servings"] == 4
    assert len(data["ingredients"]) == 2
    assert data["ingredients"][0]["name"] == "Spaghetti"
    assert data["ingredients"][1]["name"] == "Olive Oil"


def test_duplicate_recipe_name_returns_409(client):
    client.post("/recipes/", json={"name": "Tacos", "ingredients": []})
    response = client.post(
        "/recipes/", json={"name": "  tacos  ", "ingredients": []})
    assert response.status_code == 409


def test_invalid_ingredient_quantity_returns_422(client):
    # Recipe ingredients must be strictly > 0.0
    response = client.post(
        "/recipes/",
        json={
            "name": "Bad Recipe",
            "ingredients": [{"name": "Salt", "quantity": 0.0, "unit": "tsp"}],
        },
    )
    assert response.status_code == 422


def test_list_and_get_recipe(client):
    created = client.post(
        "/recipes/",
        json={
            "name": "Grilled Cheese",
            "ingredients": [{"name": "Bread", "quantity": 2, "unit": "slices"}],
        },
    ).json()
    recipe_id = created["id"]

    list_res = client.get("/recipes/")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    get_res = client.get(f"/recipes/{recipe_id}")
    assert get_res.status_code == 200
    assert get_res.json()["name"] == "Grilled Cheese"
    assert len(get_res.json()["ingredients"]) == 1


def test_patch_recipe_details_and_replace_ingredients(client):
    created = client.post(
        "/recipes/",
        json={
            "name": "Omelette",
            "servings": 1,
            "ingredients": [{"name": "Eggs", "quantity": 3, "unit": "count"}],
        },
    ).json()
    recipe_id = created["id"]

    # 1. Partial update on servings leaves ingredients untouched
    res1 = client.patch(f"/recipes/{recipe_id}", json={"servings": 2})
    assert res1.status_code == 200
    assert res1.json()["servings"] == 2
    assert len(res1.json()["ingredients"]) == 1

    # 2. Providing a new ingredients list replaces the old one
    res2 = client.patch(
        f"/recipes/{recipe_id}",
        json={
            "ingredients": [
                {"name": "Eggs", "quantity": 6, "unit": "count"},
                {"name": "Cheddar Cheese", "quantity": 0.5, "unit": "cup"},
            ]
        },
    )
    assert res2.status_code == 200
    assert len(res2.json()["ingredients"]) == 2

    # 3. Explicit null on required fields is rejected
    res_null = client.patch(
        f"/recipes/{recipe_id}", json={"ingredients": None})
    assert res_null.status_code == 422


def test_add_and_remove_single_ingredient(client):
    created = client.post(
        "/recipes/",
        json={
            "name": "Tomato Soup",
            "ingredients": [{"name": "Tomatoes", "quantity": 4, "unit": "count"}],
        },
    ).json()
    recipe_id = created["id"]

    # Add a single ingredient
    add_res = client.post(
        f"/recipes/{recipe_id}/ingredients",
        json={"name": "  garlic ", "quantity": 2, "unit": "cloves"},
    )
    assert add_res.status_code == 201
    ing_id = add_res.json()["id"]
    assert add_res.json()["name"] == "Garlic"

    # Remove that single ingredient
    del_res = client.delete(f"/recipes/{recipe_id}/ingredients/{ing_id}")
    assert del_res.status_code == 204

    # Confirm only the original ingredient remains
    get_res = client.get(f"/recipes/{recipe_id}")
    assert len(get_res.json()["ingredients"]) == 1


def test_delete_recipe_cascades_ingredients(client):
    created = client.post(
        "/recipes/",
        json={
            "name": "Smoothie",
            "ingredients": [{"name": "Banana", "quantity": 1, "unit": "count"}],
        },
    ).json()
    recipe_id = created["id"]

    del_res = client.delete(f"/recipes/{recipe_id}")
    assert del_res.status_code == 204

    assert client.get(f"/recipes/{recipe_id}").status_code == 404
