from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..models import Application, ApplicationStatus
from .. import db

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    """Декоратор: доступ только для администратора."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("Доступ запрещён", "error")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route("/")
@login_required
@admin_required
def panel():
    # Фильтрация по статусу
    status_filter = request.args.get("status", "")
    query = Application.query.order_by(Application.created_at.desc())
    if status_filter in ApplicationStatus.ALL:
        query = query.filter_by(status=status_filter)

    # Пагинация
    page = request.args.get("page", 1, type=int)
    per_page = 10
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return render_template("admin.html",
                           apps=pagination.items,
                           pagination=pagination,
                           ApplicationStatus=ApplicationStatus,
                           current_status=status_filter)


@admin_bp.route("/update/<int:app_id>", methods=["POST"])
@login_required
@admin_required
def update_status(app_id):
    app_obj = Application.query.get_or_404(app_id)
    new_status = request.form.get("status")

    if new_status not in ApplicationStatus.ALL:
        flash("Некорректный статус", "error")
        return redirect(url_for("admin.panel"))

    app_obj.status = new_status
    db.session.commit()
    flash(f"Статус заявки #{app_id} обновлён: «{new_status}»", "success")
    return redirect(request.referrer or url_for("admin.panel"))
