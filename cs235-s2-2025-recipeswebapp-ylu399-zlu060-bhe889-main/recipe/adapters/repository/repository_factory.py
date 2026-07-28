import os
from typing import Union
from recipe.adapters.repository.abstract_repository import AbstractRepository
from recipe.adapters.repository.memory_repository import MemoryRepository
from recipe.adapters.repository.database_repository import DatabaseRepository


class RepositoryFactory:


    @staticmethod
    def create_repository(app=None) -> AbstractRepository:

        raw_value = os.getenv('REPOSITORY', 'memory') or 'memory'
        repository_type = raw_value.strip().strip("'\"").lower()

        if repository_type == 'database':
            return DatabaseRepository(app)
        elif repository_type == 'memory':
            return MemoryRepository()
        else:
            raise ValueError(f"Unsupported repository type: {repository_type}. Supported types are: memory, database")

    @staticmethod
    def get_repository_type() -> str:
        raw_value = os.getenv('REPOSITORY', 'memory') or 'memory'
        return raw_value.strip().strip("'\"").lower()

    @staticmethod
    def is_database_mode() -> bool:
        return RepositoryFactory.get_repository_type() == 'database'

    @staticmethod
    def is_memory_mode() -> bool:

        return RepositoryFactory.get_repository_type() == 'memory'