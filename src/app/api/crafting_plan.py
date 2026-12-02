from flask import Blueprint, request, Response, current_app
from app.services.game_service import GameService
from crafterlib.craftutils import make_crafting_plan

bp = Blueprint('crafting_plan', __name__)

@bp.route('/games/<int:game_id>/crafting_plan', methods=['GET'])
def crafting_plan(game_id: int):
    game_data = GameService.load_game_data(game_id)
    item_id = request.args.get('item_id', type=int)
    quantity = request.args.get('quantity', type=float)

    item_obj = game_data.get_item_by_id(item_id)
    item_name = item_obj.name

    plan = make_crafting_plan(game_data, {item_name: quantity})
    plan_dict = {
        "ingredients": plan.ingredients,
        "leftovers": plan.leftovers
    }
    return Response(
        current_app.json.dumps(plan_dict, sort_keys=False), mimetype="application/json"
    ), 200