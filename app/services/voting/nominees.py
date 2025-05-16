class Nominees:
    def __init__(self, session, max_count_nominees=5):  # TODO: add session to code
        self.nominees = []
        self.max_count_nominees = max_count_nominees

    def add(self, candidate):
        self.nominees.append(candidate)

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
