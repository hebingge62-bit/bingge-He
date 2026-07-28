from typing import List, Optional, Dict, Any
from recipe.adapters.repository.abstract_repository import AbstractRepository
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.category import Category
from recipe.domainmodel.author import Author
from math import ceil
from random import sample
from datetime import datetime
from datetime import datetime


class RecipeService:
    def __init__(self, repository: AbstractRepository):
        self.repository = repository
        # 添加缓存
        self._cache = {}
        self._cache_timeout = 300  # 5分钟缓存

    def _paginate(self, items, page: int, per_page: int):
        total = len(items)
        pages = max(1, ceil(total / per_page)) if per_page and total > 0 else 0

        if page > pages and pages > 0:
            return {
                "items": [],
                "page": page,
                "pages": pages,
                "total": total,
                "has_prev": False,
                "has_next": False,
                "prev_page": None,
                "next_page": None
            }

        page = max(1, min(page, pages)) if pages > 0 else 1
        start = (page - 1) * per_page
        end = start + per_page

        return {
            "items": items[start:end],
            "page": page,
            "pages": pages,
            "total": total,
            "has_prev": page > 1,
            "has_next": page < pages,
            "prev_page": page - 1 if page > 1 else None,
            "next_page": page + 1 if page < pages else None
        }

    def _sort_recipes(self, recipes, sort_by: str, sort_order: str):
        if not recipes:
            return recipes

        sort_keys = {
            "name": lambda r: r.name.lower(),
            "author": lambda r: r.author.name.lower(),
            "cook_time": lambda r: r.cook_time,
            "preparation_time": lambda r: r.preparation_time,
            "created_date": lambda r: r.date
        }

        key_func = sort_keys.get(sort_by, sort_keys["name"])
        sorted_recipes = sorted(recipes, key=key_func, reverse=(sort_order == "desc"))

        return sorted_recipes

    def get_all_recipes(self, page: int = 1, per_page: int = 12,
                        sort_by: str = "name", sort_order: str = "asc") -> Dict[str, Any]:
        recipes = self.repository.list_recipes()
        sorted_recipes = self._sort_recipes(recipes, sort_by, sort_order)
        return self._paginate(sorted_recipes, page, per_page)

    def get_recipe_by_id(self, recipe_id: int) -> Optional[Recipe]:
        return self.repository.get_recipe(recipe_id)

    def get_all_categories(self) -> List[Category]:
        return self.repository.list_categories()

    def get_category_by_name(self, category_name: str) -> Optional[Category]:
        return self.repository.get_category(category_name)

    def get_all_authors(self) -> List[Author]:
        return self.repository.list_authors()

    def get_author_by_id(self, author_id: int) -> Optional[Author]:
        return self.repository.get_author(author_id)

    def search_recipes(self, query: str = "", category: str = "", author: str = "",
                       sort_by: str = "name", sort_order: str = "asc") -> List[Recipe]:
        """Search recipes"""
        recipes = self.repository.list_recipes()

        if query:
            query_lower = query.lower()
            recipes = [r for r in recipes if
                       query_lower in r.name.lower() or
                       query_lower in r.description.lower() or
                       any(query_lower in ing.lower() for ing in r.ingredients)]

        if category:
            recipes = [r for r in recipes if r.category and r.category.name == category]

        if author:
            recipes = [r for r in recipes if r.author.name == author]

        return self._sort_recipes(recipes, sort_by, sort_order)

    def get_home_data(self) -> Dict[str, Any]:
        # 检查缓存
        cache_key = 'home_data'
        current_time = datetime.now().timestamp()

        if cache_key in self._cache:
            cached_data, cache_time = self._cache[cache_key]
            if current_time - cache_time < self._cache_timeout:
                return cached_data

        # 缓存过期或不存在，重新加载数据
        all_recipes = self.repository.list_recipes()
        all_categories = self.repository.list_categories()

        featured = sample(all_recipes, min(6, len(all_recipes))) if all_recipes else []

        recipe_of_day = None
        if all_recipes:
            day_of_year = datetime.now().timetuple().tm_yday
            recipe_of_day = all_recipes[day_of_year % len(all_recipes)]

        # 使用_recipe_count属性进行排序
        categories = sorted(all_categories, key=lambda c: getattr(c, '_recipe_count', len(c.recipes)), reverse=True)[
            :6] if all_categories else []

        stats = {
            'total_recipes': len(all_recipes),
            'total_authors': len(set(recipe.author for recipe in all_recipes if recipe.author)),
            'total_categories': len(all_categories),
            'avg_rating': sum(recipe.rating or 0 for recipe in all_recipes) / len(all_recipes) if all_recipes else 0
        }

        result = {
            'featured': featured,
            'recipe_of_day': recipe_of_day,
            'categories': categories,
            'stats': stats
        }

        # 更新缓存
        self._cache[cache_key] = (result, current_time)

        return result