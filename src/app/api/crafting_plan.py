from flask import Blueprint, request, Response, current_app, jsonify
from app.services.game_service import GameService
from crafterlib.craftutils import make_crafting_plan
from math import isfinite

bp = Blueprint('crafting_plan', __name__)

@bp.route('/games/<int:game_id>/crafting_plan', methods=['GET'])
def crafting_plan(game_id: int):
    game_data = GameService.load_game_data(game_id)
    if game_data is None:
        return jsonify({"error": "Game not found"}), 404
    item_id = request.args.get('item_id', type=int)
    quantity = request.args.get('quantity', type=float)

    if item_id is None or quantity is None:
        return jsonify({"error": "Valid item_id and quantity are required"}), 400

    if not isfinite(quantity) or quantity <= 0:
        if quantity == 0:
            return jsonify({"ingredients": {}, "leftovers": {}}), 200 # Returns an empty crafting plan when quantity is 0
        else:
            return jsonify({"error":"Quantity must be a positive finite number"}), 400

    item_obj = game_data.get_item_by_id(item_id) # Gets the item obj so we can then get it's name
    if item_obj is None:
        return jsonify({"error": "Item not found"}), 404
    try:
        item_name = item_obj.name # Gets the items name
        plan = make_crafting_plan(game_data, {item_name: quantity}) # Generates the crafting plan, raises a ValueError if the item is not in the crafting graph
    except (ValueError, AttributeError):
        return jsonify({"error": "Item not found"}), 404

    plan_dict = {
        "ingredients": plan.ingredients,
        "leftovers": plan.leftovers
    }

    # Removes json's deafault ordering so it writes out the correct crafting_plan order instead
    return Response(
        current_app.json.dumps(plan_dict, sort_keys=False), mimetype="application/json"
    ), 200