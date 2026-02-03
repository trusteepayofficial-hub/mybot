def extract_user_info(user):
    return {
        "user_id": user.id,
        "username": user.username or "N/A",
        "first_name": user.first_name or "",
        "last_name": user.last_name or "",
        "language_code": user.language_code or "N/A"
    }
