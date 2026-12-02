from app.api import crafting_plan as crafting_plan_module

def test_successful_crafting_plan(client):
    r = client.get("api/games/1/crafting_plan?item_id=786&quantity=23")

    assert r.status_code == 200
    assert r.mimetype == "application/json"
    assert isinstance(r.json, dict)

    assert "ingredients" in r.json
    assert "leftovers" in r.json

    assert r.json["ingredients"] == {
        "Logs": 6,
        "Iron Block": 8,
        "Planks": 24,
        "Iron Ingot": 72,
        "Stick": 48,
        "Iron Pickaxe": 23
    }

    assert r.json["leftovers"] == {
        "Iron Ingot": 3,
        "Stick": 2
    }

def test_crafting_plan_missing_game(client):
    r = client.get("api/games/9999999/crafting_plan?item_id=786&quantity=23")

    assert r.status_code == 404
    assert r.json == {"error": "Game not found"}

def test_crafting_plan_missing_id(client):
    r = client.get("api/games/1/crafting_plan?quantity=23")

    assert r.status_code == 400
    assert r.json == {"error": "Valid item_id and quantity are required"}

def test_crafting_plan_missing_quantity(client):
    r = client.get("api/games/1/crafting_plan?item_id=786")

    assert r.status_code == 400
    assert r.json == {"error": "Valid item_id and quantity are required"}

def test_crafting_plan_invalid_id(client):
    r = client.get("api/games/1/crafting_plan?item_id=hello&quantity=23")

    assert r.status_code == 400
    assert r.json == {"error": "Valid item_id and quantity are required"}

def test_crafting_plan_invalid_quantity(client):
    r = client.get("api/games/1/crafting_plan?item_id=786&quantity=hello")

    assert r.status_code == 400
    assert r.json == {"error": "Valid item_id and quantity are required"}

def test_crafting_plan_unknown_item(client):
    r = client.get("api/games/1/crafting_plan?item_id=999999999&quantity=23")

    assert r.status_code == 404
    assert r.json == {"error": "Item not found"}

def test_crafting_plan_zero_quantity(client):
    r = client.get("api/games/1/crafting_plan?item_id=786&quantity=0")

    assert r.status_code == 200
    assert r.json == {"ingredients": {}, "leftovers": {}}

def test_crafting_plan_negative_quantity(client):
    r = client.get("api/games/1/crafting_plan?item_id=786&quantity=-1")

    assert r.status_code == 400
    assert r.json == {"error":"Quantity must be a positive finite number"}

def test_crafting_plan_nan_quantity(client):
    r = client.get("api/games/1/crafting_plan?item_id=786&quantity=nan")

    assert r.status_code == 400
    assert r.json == {"error":"Quantity must be a positive finite number"}

def test_crafting_plan_inf_quantity(client):
    r = client.get("api/games/1/crafting_plan?item_id=786&quantity=inf")

    assert r.status_code == 400
    assert r.json == {"error":"Quantity must be a positive finite number"}

# Simulates make_crafting_plan raising a ValueError when the item cannot be found in the crafting graph
def test_crafting_plan_value_error(client, monkeypatch):
    def raise_value_error(*args, **kwargs):
        raise ValueError("Item not found in graph")

    monkeypatch.setattr(
        crafting_plan_module,
        "make_crafting_plan",
        raise_value_error
    )

    r = client.get("/api/games/1/crafting_plan?item_id=786&quantity=23")

    assert r.status_code == 404
    assert r.json == {"error": "Item not found"}


# Simulates an item object without a name attribute to trigger an AttributeError
def test_crafting_plan_attribute_error(client, monkeypatch):
    class FakeGameData:
        def get_item_by_id(self, item_id):
            return object()

    monkeypatch.setattr(
        crafting_plan_module.GameService,
        "load_game_data",
        lambda game_id: FakeGameData()
    )

    r = client.get("/api/games/1/crafting_plan?item_id=786&quantity=23")

    assert r.status_code == 404
    assert r.json == {"error": "Item not found"}