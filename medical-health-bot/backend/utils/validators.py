import re


def validate_email(email):
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None


def validate_password(password):
    """
    At least:
    - 6 characters
    """
    return len(password) >= 6


def validate_message(message):
    if not message or not message.strip():
        return False
    return True


def validate_coordinates(lat, lon):
    try:
        lat = float(lat)
        lon = float(lon)

        return -90 <= lat <= 90 and -180 <= lon <= 180
    except:
        return False


def validate_file(filename):
    allowed_extensions = ["pdf", "png", "jpg", "jpeg", "txt"]

    if "." not in filename:
        return False

    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_extensions