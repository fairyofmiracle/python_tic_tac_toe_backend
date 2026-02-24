"""Модуль регистрации компонентов Flask."""

def register_blueprints(app):
    from web.route import game_bp
    from web.route.auth_routes import auth_bp
    app.register_blueprint(game_bp)
    app.register_blueprint(auth_bp)
