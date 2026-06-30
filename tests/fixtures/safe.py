import secrets


def issue_token():
    return secrets.token_urlsafe(32)
