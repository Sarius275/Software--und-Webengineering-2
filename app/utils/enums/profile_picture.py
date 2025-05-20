from enum import Enum


class ProfilePicture(Enum):
    """Enum for predefined profile pictures"""

    DEFAULT = "1.webp"
    PICTURE_2 = "2.webp"
    PICTURE_3 = "3.webp"
    PICTURE_4 = "4.webp"
    PICTURE_5 = "5.webp"
    PICTURE_6 = "6.webp"
    PICTURE_7 = "7.webp"
    PICTURE_8 = "8.webp"
    PICTURE_9 = "9.webp"
    PICTURE_10 = "10.webp"

    @classmethod
    def is_valid_picture(cls, picture_value: str) -> bool:
        """Check if the provided picture value exists in the enum"""
        return any(picture_value == item.value for item in cls)
