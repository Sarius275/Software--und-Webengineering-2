class Nominees:
    def __init__(self, session, max_count_nominees=5):  # TODO: add session to code
        self.nominees = []
        self.max_count_nominees = max_count_nominees

    def add(self, candidate):
        self.nominees.append(candidate)

    class Nominees:
        """
        Represents a collection of nominees in a voting system.

        Attributes:
            nominees (list): A list of candidate objects.
            max_count_nominees (int): The maximum number of nominees allowed.

        Methods:
            add(candidate):
                Adds a candidate to the nominees list.

            remove(candidate):
                Removes a candidate from the nominees list.

            get_nominees() -> list:
                Returns the list of current nominees.

            clear():
                Clears all nominees from the list.

            count() -> int:
                Returns the current number of nominees.

            nomination_complete() -> bool:
                Checks if the maximum number of nominees has been reached.

            submit() -> list:
                Submits the nominees if the nomination is complete.
        """

        def __init__(self, session, max_count_nominees=5):
            """
            Initializes a new Nominees instance.

            Args:
                session: The session associated with the nominees.
                max_count_nominees (int): The maximum number of nominees allowed. Default is 5.
            """
            self.nominees = []
            self.max_count_nominees = max_count_nominees

        def add(self, candidate):
            """
            Adds a candidate to the nominees list.

            Args:
                candidate: The candidate to be added.
            """
            self.nominees.append(candidate)

        def remove(self, candidate):
            """
            Removes a candidate from the nominees list.

            Args:
                candidate: The candidate to be removed.
            """
            self.nominees.remove(candidate)

        def get_nominees(self):
            """
            Returns the list of current nominees.

            Returns:
                list: The list of nominees.
            """
            return self.nominees

        def clear(self):
            """
            Clears all nominees from the list.
            """
            self.nominees = []

        def count(self):
            """
            Returns the current number of nominees.

            Returns:
                int: The number of nominees.
            """
            return len(self.nominees)

        def nomination_complete(self):
            """
            Checks if the maximum number of nominees has been reached.

            Returns:
                bool: True if the maximum number of nominees is reached, False otherwise.
            """
            return self.count() >= self.max_count_nominees

        def submit(self):
            """
            Submits the nominees if the nomination is complete.

            Returns:
                list: The list of nominees if the nomination is complete.
            """
            if self.nomination_complete():
                return self.nominees

    def remove(self, candidate):
        self.nominees.remove(candidate)

    def get_nominees(self):
        return self.nominees

    def clear(self):
        self.nominees = []

    def count(self):
        return len(self.nominees)

    def nomination_complete(self):
        return self.count() >= self.max_count_nominees

    def submit(self):
        if self.nomination_complete():
            return self.nominees
