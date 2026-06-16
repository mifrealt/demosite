import re
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..models import Application, ApplicationStatus, PaymentMethod, Review, COURSES
from .. import db

main_bp = Blueprint("main", __name__)

RE_DATE = re.compile(r"^\d{2}\.\d{2}\.\d{4}$")


@main_bp.route("/applications")
@login_required
def applications():
    user_apps = Application.query.filter_by(user_id=current_user.id)\
        .order_by(Application.created_at.desc()).all()
    return render_template("applications.html", apps=user_apps,
                           ApplicationStatus=ApplicationStatus)


@main_bp.route("/apply", methods=["GET", "POST"])
@login_required
def apply():
    if request.method == "POST":
        course = request.form.get("course", "").strip()
        start_date = request.form.get("start_date", "").strip()
        payment = request.form.get("payment", "").strip()

        errors = {}

        if course not in COURSES:
            errors["course"] = "Выберите курс из списка"

        if not RE_DATE.match(start_date):
            errors["start_date"] = "Формат даты: ДД.ММ.ГГГГ"

        if payment not in PaymentMethod.ALL:
            errors["payment"] = "Выберите способ оплаты"

        if errors:
            return render_template("apply.html", errors=errors, form=request.form,
                                   courses=COURSES, payment_methods=PaymentMethod.ALL)

        app_obj = Application(user_id=current_user.id, course=course,
                              start_date=start_date, payment=payment)
        db.session.add(app_obj)
        db.session.commit()

        flash("Заявка отправлена на рассмотрение!", "success")
        return redirect(url_for("main.applications"))

    return render_template("apply.html", errors={}, form={},
                           courses=COURSES, payment_methods=PaymentMethod.ALL)


@main_bp.route("/review/<int:app_id>", methods=["POST"])
@login_required
def leave_review(app_id):
    app_obj = Application.query.get_or_404(app_id)

    # Отзыв доступен только владельцу заявки с завершённым обучением
    if app_obj.user_id != current_user.id:
        flash("Нет доступа", "error")
        return redirect(url_for("main.applications"))

    if app_obj.status != ApplicationStatus.DONE:
        flash("Отзыв можно оставить только после завершения обучения", "error")
        return redirect(url_for("main.applications"))

    if app_obj.review:
        flash("Вы уже оставили отзыв по этой заявке", "error")
        return redirect(url_for("main.applications"))

    text = request.form.get("review_text", "").strip()
    if not text:
        flash("Текст отзыва не может быть пустым", "error")
        return redirect(url_for("main.applications"))

    review = Review(application_id=app_id, text=text)
    db.session.add(review)
    db.session.commit()
    flash("Отзыв сохранён, спасибо!", "success")
    return redirect(url_for("main.applications"))
