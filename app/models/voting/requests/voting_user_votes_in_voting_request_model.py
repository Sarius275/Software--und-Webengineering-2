import uuid


class UserVotesInVotingRequestModel:
    """Request model for getting user votes in a voting"""

    def __init__(self, voting_id: uuid, user_id: uuid):
        self.voting_id = voting_id
        self.user_id = user_id
