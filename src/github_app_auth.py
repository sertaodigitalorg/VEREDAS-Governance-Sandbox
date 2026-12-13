import os
import sys
import time
from pathlib import Path

import jwt
import requests

APP_ID = 6202335
INSTALLATION_ID = 192574167
REPOSITORY_ID = 1495560763

OWNER = "sertaodigitalorg"
REPOSITORY = "VEREDAS-Governance-Sandbox"
FULL_NAME = f"{OWNER}/{REPOSITORY}"
APP_SLUG = "veredas-governance-sandbox"

API = "https://api.github.com"

EXPECTED_PERMISSIONS = {
    "checks": "write",
    "issues": "read",
    "contents": "read",
    "metadata": "read",
    "pull_requests": "read",
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def api_request(method, path, credential, **kwargs):
    response = requests.request(
        method,
        f"{API}{path}",
        headers={
            "Authorization": f"Bearer {credential}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        timeout=30,
        allow_redirects=False,
        **kwargs,
    )

    require(
        200 <= response.status_code < 300,
        f"GitHub API: HTTP {response.status_code} - {path}",
    )

    if response.status_code == 204:
        return None

    return response.json()


def load_private_key():
    directory = (
        Path(os.environ["LOCALAPPDATA"])
        / "SertaoDigital"
        / "Governance"
        / "Keys"
    )

    keys = list(
        directory.glob(
            "veredas-governance-sandbox.*.private-key.pem"
        )
    )

    require(
        len(keys) == 1,
        "Expected exactly one private key.",
    )

    return keys[0].read_bytes()


def generate_jwt():
    now = int(time.time())

    return jwt.encode(
        {
            "iat": now - 60,
            "exp": now + 540,
            "iss": str(APP_ID),
        },
        load_private_key(),
        algorithm="RS256",
    )


def validate_target(repository_id, full_name):
    require(
        repository_id == REPOSITORY_ID
        and full_name == FULL_NAME,
        "Unauthorized repository.",
    )


def main():
    installation_token = None

    try:
        app_jwt = generate_jwt()
        print("[PASS] AUTH-01: JWT RS256 generated")

        app = api_request("GET", "/app", app_jwt)

        require(app["id"] == APP_ID, "Invalid App ID")
        require(app["slug"] == APP_SLUG, "Invalid App slug")
        require(
            app["owner"]["login"] == OWNER,
            "Invalid App owner",
        )

        print("[PASS] AUTH-02: GitHub App authenticated")

        installation = api_request(
            "GET",
            f"/app/installations/{INSTALLATION_ID}",
            app_jwt,
        )

        require(
            installation["id"] == INSTALLATION_ID,
            "Invalid installation ID",
        )
        require(
            installation["app_id"] == APP_ID,
            "Invalid installation App",
        )
        require(
            installation["account"]["login"] == OWNER,
            "Invalid installation owner",
        )
        require(
            installation["repository_selection"] == "selected",
            "Installation is not restricted",
        )
        require(
            installation["permissions"] == EXPECTED_PERMISSIONS,
            "Unexpected installation permissions",
        )

        token_data = api_request(
            "POST",
            f"/app/installations/{INSTALLATION_ID}/access_tokens",
            app_jwt,
            json={
                "repository_ids": [REPOSITORY_ID],
                "permissions": EXPECTED_PERMISSIONS,
            },
        )

        installation_token = token_data["token"]

        print("[PASS] AUTH-03: Installation token issued")

        repositories = api_request(
            "GET",
            "/installation/repositories?per_page=100",
            installation_token,
        )

        require(
            repositories["total_count"] == 1
            and len(repositories["repositories"]) == 1,
            "Unexpected repository scope",
        )

        repository = repositories["repositories"][0]

        validate_target(
            repository["id"],
            repository["full_name"],
        )

        print("[PASS] AUTH-04: Repository scope validated")

        require(
            token_data["permissions"] == EXPECTED_PERMISSIONS,
            "Unexpected token permissions",
        )

        print("[PASS] AUTH-05: Token permissions validated")

        for branch in ("main", "integration", "community"):
            result = api_request(
                "GET",
                f"/repos/{FULL_NAME}/branches/{branch}",
                installation_token,
            )

            require(
                result["name"] == branch,
                "Unexpected branch",
            )

            print(f"       Branch: {branch}")

        print("[PASS] AUTH-06: Branch access validated")

        try:
            validate_target(0, "unauthorized/repository")
        except RuntimeError:
            print("[PASS] AUTH-07: Local target rejected")
        else:
            raise RuntimeError("Unauthorized target accepted")

    finally:
        if installation_token:
            api_request(
                "DELETE",
                "/installation/token",
                installation_token,
            )

            print("[PASS] AUTH-08: Installation token revoked")

    print("[PASS] Authentication smoke test completed")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"[FAIL] {type(error).__name__}")
        if isinstance(error, RuntimeError):
            print(str(error))
        sys.exit(1)
