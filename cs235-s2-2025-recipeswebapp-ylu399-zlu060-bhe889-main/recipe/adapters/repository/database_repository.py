"""Database Repository Implementation"""
from typing import List, Optional
from recipe.adapters.repository.abstract_repository import AbstractRepository
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.category import Category
from recipe.domainmodel.author import Author
from recipe.domainmodel.user import User
from recipe.domainmodel.review import Review
from recipe.adapters.datareader.csvdatareader import CSVDataReader
from recipe.adapters.repository.orm import (
    db, AuthorORM, CategoryORM, NutritionORM, RecipeORM,
    RecipeImageORM, RecipeIngredientORM, RecipeInstructionORM,
    UserORM, ReviewORM, FavouriteORM, DomainConverter
)


class DatabaseRepository(AbstractRepository):
    """Database Repository Implementation"""

    def __init__(self, app=None):
        if app:
            # check QLAlchemy it been initialized
            if 'sqlalchemy' not in app.extensions:
                db.init_app(app)
            with app.app_context():
                # Check if the database file exists and create the table only during the first run
                import os
                db_path = app.config.get('SQLALCHEMY_DATABASE_URI', '').replace('sqlite:///', '')
                if not os.path.exists(db_path):
                    # Create all tables
                    db.create_all()
                    print("The database table has been created successfully")
                else:
                    print("The database file already exists. Skip table creation")

    def load_data(self, csv_reader: CSVDataReader) -> None:
        print("Start loading data from the CSV file...")

        # Clear the existing data (delete in order of dependency)
        db.session.query(FavouriteORM).delete()
        db.session.query(ReviewORM).delete()
        db.session.query(RecipeImageORM).delete()
        db.session.query(RecipeIngredientORM).delete()
        db.session.query(RecipeInstructionORM).delete()
        db.session.query(RecipeORM).delete()
        db.session.query(NutritionORM).delete()
        db.session.query(CategoryORM).delete()
        db.session.query(AuthorORM).delete()
        db.session.commit()

        # ask CSV data
        recipes = csv_reader.read_all_recipes()
        print(f"It was read from the CSV file {len(recipes)} recipes")

        # Batch processing of data
        authors_dict = {}
        categories_dict = {}
        nutrition_dict = {}

        for recipe in recipes:
            # worker process
            if recipe.author and recipe.author.id not in authors_dict:
                existing_author = AuthorORM.query.filter_by(name=recipe.author.name).first()
                if existing_author:
                    authors_dict[recipe.author.id] = existing_author
                else:
                    author_orm = AuthorORM(id=recipe.author.id, name=recipe.author.name)
                    db.session.add(author_orm)
                    authors_dict[recipe.author.id] = author_orm


            if recipe.category and recipe.category.name not in categories_dict:
                existing_category = CategoryORM.query.filter_by(name=recipe.category.name).first()
                if existing_category:
                    categories_dict[recipe.category.name] = existing_category
                else:
                    category_orm = CategoryORM(name=recipe.category.name)
                    db.session.add(category_orm)
                    categories_dict[recipe.category.name] = category_orm


            if recipe.nutrition and recipe.nutrition.id not in nutrition_dict:
                nutrition_orm = NutritionORM(
                    id=recipe.nutrition.id,
                    calories=recipe.nutrition.calories,
                    fat=recipe.nutrition.fat,
                    saturated_fat=recipe.nutrition.saturated_fat,
                    cholesterol=recipe.nutrition.cholesterol,
                    sodium=recipe.nutrition.sodium,
                    carbohydrates=recipe.nutrition.carbohydrates,
                    fiber=recipe.nutrition.fiber,
                    sugar=recipe.nutrition.sugar,
                    protein=recipe.nutrition.protein
                )
                db.session.add(nutrition_orm)
                nutrition_dict[recipe.nutrition.id] = nutrition_orm

        # Submit the author, category and nutrition information
        db.session.commit()
        print(f"create {len(authors_dict)} author，{len(categories_dict)} category，{len(nutrition_dict)} nutrition")

        for recipe in recipes:
            # create recipe ORM
            recipe_orm = RecipeORM(
                id=recipe.id,
                name=recipe.name,
                description=recipe.description,
                cook_time=recipe.cook_time,
                preparation_time=recipe.preparation_time,
                date_published=recipe.date,
                servings=recipe.servings,
                recipe_yield=recipe.recipe_yield,
                rating=recipe.rating
            )

            # 设置外键关系
            if recipe.author:
                recipe_orm.author_id = recipe.author.id
            if recipe.category:
                recipe_orm.category_name = recipe.category.name
            if recipe.nutrition:
                recipe_orm.nutrition_id = recipe.nutrition.id

            db.session.add(recipe_orm)

            # image
            for i, image_url in enumerate(recipe.images):
                image_orm = RecipeImageORM(
                    url=image_url,
                    order_index=i,
                    recipe=recipe_orm
                )
                db.session.add(image_orm)

            # Process the ingredients
            for i, (quantity, ingredient) in enumerate(zip(recipe.ingredient_quantities, recipe.ingredients)):
                ingredient_orm = RecipeIngredientORM(
                    quantity=quantity,
                    ingredient=ingredient,
                    order_index=i,
                    recipe=recipe_orm
                )
                db.session.add(ingredient_orm)


            for i, instruction in enumerate(recipe.instructions):
                instruction_orm = RecipeInstructionORM(
                    step=instruction,
                    order_index=i,
                    recipe=recipe_orm
                )
                db.session.add(instruction_orm)

        db.session.commit()
        print("CSV data loading completed!")

    def list_recipes(self) -> List[Recipe]:

        from sqlalchemy.orm import joinedload

        recipe_orms = RecipeORM.query.options(
            joinedload(RecipeORM.author),
            joinedload(RecipeORM.nutrition)
        ).all()

        return [DomainConverter.recipe_to_domain(recipe_orm) for recipe_orm in recipe_orms]

    def get_recipe(self, recipe_id: int) -> Optional[Recipe]:

        from sqlalchemy.orm import joinedload

        recipe_orm = RecipeORM.query.options(
            joinedload(RecipeORM.author),
            joinedload(RecipeORM.nutrition)
        ).get(recipe_id)

        return DomainConverter.recipe_to_domain(recipe_orm) if recipe_orm else None

    def list_categories(self) -> List[Category]:

        category_orms = CategoryORM.query.all()

        categories = []
        for category_orm in category_orms:

            from recipe.domainmodel.category import Category
            category = Category(category_orm.name, [])


            recipes = []
            for recipe_orm in category_orm.recipes:

                from recipe.domainmodel.recipe import Recipe
                from recipe.domainmodel.author import Author
                from recipe.domainmodel.nutrition import Nutrition


                author = None
                if recipe_orm.author:
                    author = Author(recipe_orm.author.id, recipe_orm.author.name)
                else:

                    author = Author(0, "Unknown Author")

                #
                nutrition = None
                if recipe_orm.nutrition:
                    nutrition = Nutrition(
                        recipe_orm.nutrition.calories,
                        recipe_orm.nutrition.sugar,
                        recipe_orm.nutrition.sodium,
                        recipe_orm.nutrition.protein,
                        recipe_orm.nutrition.saturated_fat,
                        recipe_orm.nutrition.carbohydrates
                    )


                images = [img.url for img in recipe_orm.images]


                ingredients = [ing.ingredient for ing in recipe_orm.ingredients]


                instructions = [inst.step for inst in recipe_orm.instructions]

                recipe = Recipe(
                    recipe_orm.id,
                    recipe_orm.name,
                    author,  # author third
                    recipe_orm.cook_time,
                    recipe_orm.preparation_time,
                    recipe_orm.date_published,  # created_date
                    recipe_orm.description,
                    images,  # images
                    None,  # category - 不设置分类，避免循环引用
                    [],  # ingredient_quantities
                    ingredients,  # ingredients
                    recipe_orm.rating,
                    nutrition,
                    recipe_orm.servings,
                    recipe_orm.recipe_yield,
                    instructions  # instructions
                )
                recipes.append(recipe)

            category.recipes = recipes
            categories.append(category)
        return categories

    def get_category(self, category_name: str) -> Optional[Category]:

        category_orm = CategoryORM.query.get(category_name)

        if not category_orm:
            return None


        from recipe.domainmodel.category import Category
        category = Category(category_orm.name, [])


        recipes = []
        for recipe_orm in category_orm.recipes:

            from recipe.domainmodel.recipe import Recipe
            from recipe.domainmodel.author import Author
            from recipe.domainmodel.nutrition import Nutrition


            author = None
            if recipe_orm.author:
                author = Author(recipe_orm.author.id, recipe_orm.author.name)
            else:

                author = Author(0, "Unknown Author")


            nutrition = None
            if recipe_orm.nutrition:
                nutrition = Nutrition(
                    recipe_orm.nutrition.calories,
                    recipe_orm.nutrition.sugar,
                    recipe_orm.nutrition.sodium,
                    recipe_orm.nutrition.protein,
                    recipe_orm.nutrition.saturated_fat,
                    recipe_orm.nutrition.carbohydrates
                )


            images = [img.url for img in recipe_orm.images]


            ingredients = [ing.ingredient for ing in recipe_orm.ingredients]


            instructions = [inst.step for inst in recipe_orm.instructions]


            recipe = Recipe(
                recipe_orm.id,
                recipe_orm.name,
                author,  # author third
                recipe_orm.cook_time,
                recipe_orm.preparation_time,
                recipe_orm.date_published,  # created_date
                recipe_orm.description,
                images,  # images
                None,
                [],  # ingredient_quantities
                ingredients,  # ingredients
                recipe_orm.rating,
                nutrition,
                recipe_orm.servings,
                recipe_orm.recipe_yield,
                instructions  # instructions
            )
            recipes.append(recipe)

        category.recipes = recipes
        return category

    def list_authors(self) -> List[Author]:
        """get all authors"""
        author_orms = AuthorORM.query.all()
        return [DomainConverter.author_to_domain(author_orm) for author_orm in author_orms]

    def get_author(self, author_id: int) -> Optional[Author]:
        """Obtain the author based by ID"""
        author_orm = AuthorORM.query.get(author_id)
        return DomainConverter.author_to_domain(author_orm) if author_orm else None

    def add_recipe(self, recipe: Recipe) -> None:
        recipe_orm = DomainConverter.recipe_to_orm(recipe)
        db.session.merge(recipe_orm)
        db.session.commit()

    def add_category(self, category: Category) -> None:
        """add category"""
        category_orm = DomainConverter.category_to_orm(category)
        db.session.merge(category_orm)
        db.session.commit()

    def add_author(self, author: Author) -> None:
        """add author"""
        author_orm = DomainConverter.author_to_orm(author)
        db.session.merge(author_orm)
        db.session.commit()

    def list_users(self) -> List[User]:
        """Obtain all users"""
        user_orms = UserORM.query.all()
        return [DomainConverter.user_to_domain(user_orm) for user_orm in user_orms]

    def get_user(self, user_id: int) -> Optional[User]:
        """Obtain users based on their ids"""
        user_orm = UserORM.query.get(user_id)
        return DomainConverter.user_to_domain(user_orm) if user_orm else None

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Obtain users based on their usernames"""
        user_orm = UserORM.query.filter_by(username=username).first()
        return DomainConverter.user_to_domain(user_orm) if user_orm else None

    def get_user_by_email(self, email: str) -> Optional[User]:
        """Obtain users based on their email addresses"""
        user_orm = UserORM.query.filter_by(email=email).first()
        return DomainConverter.user_to_domain(user_orm) if user_orm else None

    def add_user(self, user: User) -> None:
        """add_user"""
        user_orm = DomainConverter.user_to_orm(user)
        db.session.merge(user_orm)
        db.session.commit()

    def get_next_user_id(self) -> int:
        """Get the next user ID"""
        max_id = db.session.query(db.func.max(UserORM.id)).scalar()
        return (max_id or 0) + 1

    def list_reviews(self) -> List[Review]:
        """Get all comments"""
        review_orms = ReviewORM.query.all()
        return [DomainConverter.review_to_domain(review_orm) for review_orm in review_orms]

    def get_review(self, review_id: int) -> Optional[Review]:
        """Get comments based on the ID"""
        review_orm = ReviewORM.query.get(review_id)
        return DomainConverter.review_to_domain(review_orm) if review_orm else None

    def add_review(self, review: Review) -> None:
        """add comments"""
        review_orm = DomainConverter.review_to_orm(review)
        db.session.merge(review_orm)
        db.session.commit()

    def remove_review(self, review: Review) -> None:
        """remove comments"""
        review_orm = ReviewORM.query.get(review.id)
        if review_orm:
            db.session.delete(review_orm)
            db.session.commit()

    def get_next_review_id(self) -> int:
        """Get the next comment ID"""
        max_id = db.session.query(db.func.max(ReviewORM.id)).scalar()
        return (max_id or 0) + 1

    def get_recipe_reviews(self, recipe: Recipe) -> List[Review]:
        review_orms = ReviewORM.query.filter_by(recipe_id=recipe.id).order_by(ReviewORM.created_at.desc()).all()
        return [DomainConverter.review_to_domain(review_orm) for review_orm in review_orms]

    def list_favourites(self) -> List['Favourite']:
        favourite_orms = FavouriteORM.query.all()
        return [DomainConverter.favourite_to_domain(favourite_orm) for favourite_orm in favourite_orms]

    def get_favourite(self, favourite_id: int) -> Optional['Favourite']:
        favourite_orm = FavouriteORM.query.get(favourite_id)
        return DomainConverter.favourite_to_domain(favourite_orm) if favourite_orm else None

    def get_user_favourites(self, user: 'User') -> List['Favourite']:
        favourite_orms = FavouriteORM.query.filter_by(user_id=user.user_id).all()
        return [DomainConverter.favourite_to_domain(favourite_orm) for favourite_orm in favourite_orms]

    def is_recipe_favourited_by_user(self, user: 'User', recipe: 'Recipe') -> bool:
        favourite_orm = FavouriteORM.query.filter_by(user_id=user.user_id, recipe_id=recipe.id).first()
        return favourite_orm is not None

    def add_favourite(self, favourite: 'Favourite') -> None:
        """add favourite"""
        favourite_orm = DomainConverter.favourite_to_orm(favourite)
        db.session.merge(favourite_orm)
        db.session.commit()

    def remove_favourite(self, favourite: 'Favourite') -> None:
        """Delete favorites"""
        favourite_orm = FavouriteORM.query.get(favourite.id)
        if favourite_orm:
            db.session.delete(favourite_orm)
            db.session.commit()

    def remove_favourite_by_user_and_recipe(self, user: 'User', recipe: 'Recipe') -> None:
        """Delete collections based on users and recipes"""
        favourite_orm = FavouriteORM.query.filter_by(user_id=user.user_id, recipe_id=recipe.id).first()
        if favourite_orm:
            db.session.delete(favourite_orm)
            db.session.commit()

    def get_next_favourite_id(self) -> int:
        """Get the next collection ID"""
        max_id = db.session.query(db.func.max(FavouriteORM.id)).scalar()
        return (max_id or 0) + 1