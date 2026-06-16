from . import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

    applications = db.relationship("Application", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Статусы заявки
class ApplicationStatus:
    NEW = "Новая"
    IN_PROGRESS = "Идет обучение"
    DONE = "Обучение завершено"

    ALL = [NEW, IN_PROGRESS, DONE]


# Способы оплаты
class PaymentMethod:
    CASH = "Наличными"
    TRANSFER = "Переводом по номеру телефона"

    ALL = [CASH, TRANSFER]


# Список курсов (легко расширить)
COURSES = [
    "Основы алгоритмизации и программирования",
    "Основы веб-дизайна",
    "Основы проектирования баз данных",
]


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    course = db.Column(db.String(200), nullable=False)
    start_date = db.Column(db.String(20), nullable=False)   # хранится как DD.MM.YYYY
    payment = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), default=ApplicationStatus.NEW, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    review = db.relationship("Review", backref="application", uselist=False)


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey("applications.id"), nullable=False)
    text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
