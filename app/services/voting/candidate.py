from app.models.movie import Movie


class Candidate:
    votes = 0

    def __init__(self, movie: Movie):
        self.movie = movie

    def vote(self):
        pass
