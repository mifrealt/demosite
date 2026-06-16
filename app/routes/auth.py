import re
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required
from ..models import User
from .. import db

auth_bp = Blueprint("auth", __name__)

# ── Регулярные выражения для валидации ──────────────────────────────────────
RE_LOGIN = re.compile(r"^[a-zA-Z0-9]{6,}$")
RE_PHONE = re.compile(r"^8\(\d{3}\)\d{3}-\d{2}-\d{2}$")
RE_FULLNAME = re.compile(r"^[А-ЯЁа-яё ]+$")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        login = request.form.get("login", "").strip()
        password = request.form.get("password", "")
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()

        errors = {}

        if not RE_LOGIN.match(login):
            errors["login"] = "Логин: только латиница и цифры, не менее 6 символов"
        elif User.query.filter_by(login=login).first():
            errors["login"] = "Такой логин уже занят"

        if len(password) < 8:
            errors["password"] = "Пароль: не менее 8 символов"

        if not RE_FULLNAME.match(full_name):
            errors["full_name"] = "ФИО: только кириллица и пробелы"

        if not RE_PHONE.match(phone):
            errors["phone"] = "Телефон: формат 8(XXX)XXX-XX-XX"

        if "@" not in email or "." not in email:
            errors["email"] = "Введите корректный e-mail"

        if errors:
            return render_template("register.html", errors=errors, form=request.form)

        user = User(login=login, full_name=full_name, phone=phone, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash("Регистрация прошла успешно! Войдите в систему.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html", errors={}, form={})


@auth_bp.route("/", methods=["GET", "POST"])
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_val = request.form.get("login", "").strip()
        password = request.form.get("password", "")

        # Проверка учётных данных администратора (хардкод по заданию)
        if login_val == "admin" and password == "admin":
            admin = User.query.filter_by(login="admin").first()
            if not admin:
                admin = User(login="admin", full_name="Администратор",
                             phone="8(000)000-00-00", email="admin@koroches.ru",
                             is_admin=True)
                admin.set_password("admin")
                db.session.add(admin)
                db.session.commit()
            login_user(admin)
            return redirect(url_for("admin.panel"))

        user = User.query.filter_by(login=login_val).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("main.applications"))

        flash("Неверный логин или пароль", "error")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
