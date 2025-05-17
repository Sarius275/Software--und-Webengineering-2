from flask import Blueprint, render_template
from flasgger import swag_from

bp = Blueprint("group_routes", __name__, url_prefix="/groups")


@bp.route("/groups", methods=["GET"])
@swag_from("../swagger_docs/group_routes.yaml")
def list_groups():
    """Displays all groups of the user."""
    return render_template("groups/list.html")


@bp.route("/create", methods=["POST"])
@swag_from("../swagger_docs/group_routes.yaml")
def create_group():
    """Form to create a new group."""
    return render_template("groups/create.html")


@bp.route("/<int:group_id>", methods=["GET"])
@swag_from("../swagger_docs/group_routes.yaml")
def view_group(group_id):
    """Displays details of a specific group."""
    return render_template("groups/view.html", group_id=group_id)
