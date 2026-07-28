"""Initialize Flask app."""
import os
from flask import Flask
from flask_login import LoginManager
from recipe.adapters.datareader.csvdatareader import CSVDataReader
from recipe.adapters.repository.repository_factory import RepositoryFactory


def create_app(config_name=None):
    """Construct the core application."""
    app = Flask(__name__)

    
    from config import Config
    app.config.from_object(Config)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        return app.repository.get_user(int(user_id))


    with app.app_context():
        csv_reader = CSVDataReader("recipe/adapters/data/recipes.csv")
        repository = RepositoryFactory.create_repository(app)

        app.repository = repository

        try:
            has_any_recipe = bool(repository.list_recipes())
        except Exception:
            has_any_recipe = False
        if not has_any_recipe:
            repository.load_data(csv_reader)

    with app.app_context():
        from .blueprint.homeRoutes import home_bp
        from .blueprint.browseRoutes import browse_bp
        from .blueprint.recipesRoutes import recipes_bp
        from .blueprint.categoriesRoutes import categories_bp
        from .blueprint.searchRoutes import search_bp
        from .blueprint.authRoutes import auth_bp
        from .blueprint.reviewRoutes import review_bp
        from .blueprint.favoriteRoutes import favorite_bp

        app.register_blueprint(home_bp, url_prefix='/')
        app.register_blueprint(browse_bp, url_prefix='/browse')
        app.register_blueprint(recipes_bp, url_prefix='/recipes')
        app.register_blueprint(categories_bp, url_prefix='/categories')
        app.register_blueprint(search_bp, url_prefix='/search')
        app.register_blueprint(auth_bp, url_prefix='/auth')
        app.register_blueprint(review_bp, url_prefix='/review')
        app.register_blueprint(favorite_bp, url_prefix='/favorites')

    return app