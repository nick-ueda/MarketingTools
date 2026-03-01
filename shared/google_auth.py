"""Shared OAuth 2.0 helper for Google API authentication."""

import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow


def get_credentials(scopes: list[str], credentials_dir: str) -> Credentials:
    """Load or create OAuth 2.0 credentials for the given scopes.

    Args:
        scopes: List of Google API scopes to authorize.
        credentials_dir: Path to directory containing client_secret.json
                         and where token.json will be stored.

    Returns:
        Authorized Credentials object.
    """
    token_path = os.path.join(credentials_dir, "token.json")
    client_secret_path = os.path.join(credentials_dir, "client_secret.json")

    creds = None

    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, scopes)

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    elif not creds or not creds.valid:
        if not os.path.exists(client_secret_path):
            raise FileNotFoundError(
                f"client_secret.json not found in {credentials_dir}. "
                "Download it from Google Cloud Console."
            )
        flow = InstalledAppFlow.from_client_secrets_file(client_secret_path, scopes)
        creds = flow.run_local_server(port=0)

    # Save token for future runs
    with open(token_path, "w") as f:
        f.write(creds.to_json())

    return creds
