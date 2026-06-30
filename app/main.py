from flask import Flask

from app.api.endpoints import (
    auth, seller, 
    chat, order,
    product, user,
    webhook
)
from app.db.database import db, migrate
from app.core.config import settings

from app.core.exceptions import register_exception_handlers

def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = settings.SQLALCHEMY_DATABASE_URI

    app.register_blueprint(auth.router)
    app.register_blueprint(seller.router, url_prefix="/sellers")
    app.register_blueprint(chat.router, url_prefix="/chat")
    app.register_blueprint(order.router, url_prefix="/orders")
    app.register_blueprint(product.router, url_prefix="/products")
    app.register_blueprint(user.router, url_prefix="/users")
    app.register_blueprint(webhook.router)

    db.init_app(app)
    migrate.init_app(app, db)
    chat.sock.init_app(app)
    
    register_exception_handlers(app)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run()