"""ORM"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from typing import List, Optional
import json


db = SQLAlchemy()



class BaseModel(db.Model):

    __abstract__ = True

    def to_dict(self):

        return {c.name: getattr(self, c.name) for c in self.__table__.columns}



class AuthorORM(db.Model):

    __tablename__ = 'authors'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, unique=True)


    recipes = db.relationship('RecipeORM', backref='author', lazy='dynamic')

    def __repr__(self):
        return f'<Author {self.name}>'



class CategoryORM(db.Model):

    __tablename__ = 'categories'

    name = db.Column(db.String(100), primary_key=True)
    description = db.Column(db.Text)


    recipes = db.relationship('RecipeORM', backref='category', lazy='dynamic')

    def __repr__(self):
        return f'<Category {self.name}>'



class NutritionORM(db.Model):

    __tablename__ = 'nutrition'

    id = db.Column(db.Integer, primary_key=True)
    calories = db.Column(db.Float, default=0.0)
    fat = db.Column(db.Float, default=0.0)
    saturated_fat = db.Column(db.Float, default=0.0)
    cholesterol = db.Column(db.Float, default=0.0)
    sodium = db.Column(db.Float, default=0.0)
    carbohydrates = db.Column(db.Float, default=0.0)
    fiber = db.Column(db.Float, default=0.0)
    sugar = db.Column(db.Float, default=0.0)
    protein = db.Column(db.Float, default=0.0)

    # 关系
    recipe = db.relationship('RecipeORM', backref='nutrition', uselist=False)

    def __repr__(self):
        return f'<Nutrition {self.calories} kcal>'



class RecipeORM(db.Model):

    __tablename__ = 'recipes'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    cook_time = db.Column(db.Integer, default=0)
    preparation_time = db.Column(db.Integer, default=0)
    total_time = db.Column(db.Integer, default=0)
    date_published = db.Column(db.DateTime, default=datetime.utcnow)
    servings = db.Column(db.String(50))
    recipe_yield = db.Column(db.String(50))
    rating = db.Column(db.Float)


    author_id = db.Column(db.Integer, db.ForeignKey('authors.id'))
    category_name = db.Column(db.String(100), db.ForeignKey('categories.name'))
    nutrition_id = db.Column(db.Integer, db.ForeignKey('nutrition.id'))


    images = db.relationship('RecipeImageORM', backref='recipe', lazy='dynamic', cascade='all, delete-orphan')
    ingredients = db.relationship('RecipeIngredientORM', backref='recipe', lazy='dynamic', cascade='all, delete-orphan')
    instructions = db.relationship('RecipeInstructionORM', backref='recipe', lazy='dynamic',
                                   cascade='all, delete-orphan')
    reviews = db.relationship('ReviewORM', backref='recipe', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Recipe {self.name}>'



class RecipeImageORM(db.Model):

    __tablename__ = 'recipe_images'

    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(db.String(500), nullable=False)
    alt_text = db.Column(db.String(255))
    order_index = db.Column(db.Integer, default=0)


    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)

    def __repr__(self):
        return f'<RecipeImage {self.url}>'



class RecipeIngredientORM(db.Model):

    __tablename__ = 'recipe_ingredients'

    id = db.Column(db.Integer, primary_key=True)
    quantity = db.Column(db.String(100))
    ingredient = db.Column(db.String(255), nullable=False)
    order_index = db.Column(db.Integer, default=0)


    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)

    def __repr__(self):
        return f'<RecipeIngredient {self.ingredient}>'



class RecipeInstructionORM(db.Model):

    __tablename__ = 'recipe_instructions'

    id = db.Column(db.Integer, primary_key=True)
    step = db.Column(db.Text, nullable=False)
    order_index = db.Column(db.Integer, default=0)


    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)

    def __repr__(self):
        return f'<RecipeInstruction {self.order_index}>'


class UserORM(db.Model):

    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


    reviews = db.relationship('ReviewORM', backref='user', lazy='dynamic')

    def __repr__(self):
        return f'<User {self.username}>'



class ReviewORM(db.Model):

    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Float, nullable=False)
    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)

    def __repr__(self):
        return f'<Review {self.rating} stars>'



class FavouriteORM(db.Model):

    __tablename__ = 'favourites'

    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)


    user = db.relationship('UserORM', backref='favourites')
    recipe = db.relationship('RecipeORM', backref='favourites')


    __table_args__ = (db.UniqueConstraint('user_id', 'recipe_id', name='unique_user_recipe_favourite'),)

    def __repr__(self):
        return f'<Favourite user={self.user_id} recipe={self.recipe_id}>'



class DomainConverter:


    @staticmethod
    def author_to_domain(author_orm: AuthorORM):

        from recipe.domainmodel.author import Author
        return Author(author_orm.id, author_orm.name)

    @staticmethod
    def author_to_orm(author_domain):
        """将作者领域模型转换为ORM"""
        return AuthorORM(id=author_domain.id, name=author_domain.name)

    @staticmethod
    def category_to_domain(category_orm: CategoryORM):
        """将分类ORM转换为领域模型，避免循环引用"""
        from recipe.domainmodel.category import Category


        category = Category(category_orm.name, [])

        category._from_orm = True
        category._orm_id = category_orm.id if hasattr(category_orm, 'id') else None
        return category

    @staticmethod
    def category_to_orm(category_domain):

        return CategoryORM(name=category_domain.name)

    @staticmethod
    def nutrition_to_domain(nutrition_orm: NutritionORM):

        from recipe.domainmodel.nutrition import Nutrition
        return Nutrition(
            nutrition_orm.id,
            nutrition_orm.calories,
            nutrition_orm.fat,
            nutrition_orm.saturated_fat,
            nutrition_orm.cholesterol,
            nutrition_orm.sodium,
            nutrition_orm.carbohydrates,
            nutrition_orm.fiber,
            nutrition_orm.sugar,
            nutrition_orm.protein
        )

    @staticmethod
    def nutrition_to_orm(nutrition_domain):

        return NutritionORM(
            id=nutrition_domain.id,
            calories=nutrition_domain.calories,
            fat=nutrition_domain.fat,
            saturated_fat=nutrition_domain.saturated_fat,
            cholesterol=nutrition_domain.cholesterol,
            sodium=nutrition_domain.sodium,
            carbohydrates=nutrition_domain.carbohydrates,
            fiber=nutrition_domain.fiber,
            sugar=nutrition_domain.sugar,
            protein=nutrition_domain.protein
        )

    @staticmethod
    def recipe_to_domain(recipe_orm: RecipeORM):

        from recipe.domainmodel.recipe import Recipe
        from recipe.domainmodel.author import Author
        from recipe.domainmodel.category import Category
        from recipe.domainmodel.nutrition import Nutrition


        author = DomainConverter.author_to_domain(recipe_orm.author) if recipe_orm.author else None


        category = None
        if recipe_orm.category:
            from recipe.domainmodel.category import Category
            category = Category(recipe_orm.category.name, [])


        nutrition = DomainConverter.nutrition_to_domain(recipe_orm.nutrition) if recipe_orm.nutrition else None


        if author is None:
            from recipe.domainmodel.author import Author
            author = Author(0, "Unknown Author")


        images = []
        try:
            for img in recipe_orm.images.order_by(RecipeImageORM.order_index):
                images.append(img.url)
        except:
            pass


        ingredients = []
        ingredient_quantities = []
        try:
            for ing in recipe_orm.ingredients.order_by(RecipeIngredientORM.order_index):
                ingredients.append(ing.ingredient)
                ingredient_quantities.append(ing.quantity)
        except:
            pass


        instructions = []
        try:
            for inst in recipe_orm.instructions.order_by(RecipeInstructionORM.order_index):
                instructions.append(inst.step)
        except:
            pass


        recipe = Recipe(
            recipe_id=recipe_orm.id,
            name=recipe_orm.name,
            author=author,
            cook_time=recipe_orm.cook_time,
            preparation_time=recipe_orm.preparation_time,
            created_date=recipe_orm.date_published,
            description=recipe_orm.description or "",
            images=images,
            category=category,
            ingredient_quantities=ingredient_quantities,
            ingredients=ingredients,
            rating=recipe_orm.rating,
            nutrition=nutrition,
            servings=recipe_orm.servings,
            recipe_yield=recipe_orm.recipe_yield,
            instructions=instructions
        )

        return recipe

    @staticmethod
    def recipe_to_orm(recipe_domain):

        recipe_orm = RecipeORM(
            id=recipe_domain.id,
            name=recipe_domain.name,
            description=recipe_domain.description,
            cook_time=recipe_domain.cook_time,
            preparation_time=recipe_domain.preparation_time,
            date_published=recipe_domain.date,
            servings=recipe_domain.servings,
            recipe_yield=recipe_domain.recipe_yield,
            rating=recipe_domain.rating,
            author_id = recipe_domain.author.id if recipe_domain.author else None,
            category_name = recipe_domain.category.name if recipe_domain.category else None,
            nutrition_id = recipe_domain.nutrition.id if recipe_domain.nutrition else None
        )


        return recipe_orm

    @staticmethod
    def user_to_domain(user_orm: UserORM):

        from recipe.domainmodel.user import User
        user = User(user_orm.id, user_orm.username, user_orm.email)
        user._User__password_hash = user_orm.password_hash
        return user

    @staticmethod
    def user_to_orm(user_domain):

        return UserORM(
            id=user_domain.user_id,
            username=user_domain.username,
            email=user_domain.email,
            password_hash=user_domain._User__password_hash
        )

    @staticmethod
    def review_to_domain(review_orm: ReviewORM):

        from recipe.domainmodel.review import Review
        from recipe.domainmodel.user import User
        from recipe.domainmodel.recipe import Recipe

        user = DomainConverter.user_to_domain(review_orm.user)
        recipe = DomainConverter.recipe_to_domain(review_orm.recipe)

        review = Review(
            review_orm.id,
            user,
            recipe,
            review_orm.rating,
            review_orm.comment
        )
        review._Review__created_at = review_orm.created_at
        return review

    @staticmethod
    def review_to_orm(review_domain):

        return ReviewORM(
            id=review_domain.id,
            rating=review_domain.rating,
            comment=review_domain.comment,
            created_at=review_domain.created_at,
            user_id=review_domain.user.user_id,
            recipe_id=review_domain.recipe.id
        )

    @staticmethod
    def favourite_to_domain(favourite_orm):

        from recipe.domainmodel.favourite import Favourite
        from recipe.domainmodel.user import User
        from recipe.domainmodel.recipe import Recipe

        user = DomainConverter.user_to_domain(favourite_orm.user)
        recipe = DomainConverter.recipe_to_domain(favourite_orm.recipe)

        favourite = Favourite(
            favourite_orm.id,
            user,
            recipe
        )
        return favourite

    @staticmethod
    def favourite_to_orm(favourite_domain):

        return FavouriteORM(
            id=favourite_domain.id,
            user_id=favourite_domain.user.user_id,
            recipe_id=favourite_domain.recipe.id
        )