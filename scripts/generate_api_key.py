"""Generate a cryptographically random HighNode API key for an operator-managed deployment."""
import secrets


def main():
    print(secrets.token_urlsafe(48))


if __name__ == "__main__":
    main()
