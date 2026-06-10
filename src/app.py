import logging
from flask import Flask
from src.models.database import Base, engine
from src.routes.users import users_bp
from src.routes.products import products_bp
from src.routes.orders import orders_bp

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)


def create_app():
    app = Flask(__name__)
    Base.metadata.create_all(bind=engine)

    app.register_blueprint(users_bp, url_prefix="/api")
    app.register_blueprint(products_bp, url_prefix="/api")
    app.register_blueprint(orders_bp, url_prefix="/api")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
