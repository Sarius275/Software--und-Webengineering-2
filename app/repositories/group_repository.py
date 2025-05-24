from app.repositories import Repository, DatabaseConnector, UserRepository


class GroupRepository(Repository):
    """Class to manage the groups in the database"""

    _instance = None

    def __new__(cls, database: DatabaseConnector, user_repository: UserRepository):
        if cls._instance is None:
            cls._instance = super(GroupRepository, cls).__new__(cls)
            cls._instance.__init__(database=database, user_repository=user_repository)
        return cls._instance

    def __init__(self, database: DatabaseConnector, user_repository: UserRepository):
        super().__init__(database)
        self.database = database
        self.user_repository = user_repository
