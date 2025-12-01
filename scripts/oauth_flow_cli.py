import os
import requests
from dotenv import load_dotenv

# Charge les variables d'environnement depuis .env
load_dotenv()

CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://127.0.0.1:8000/callback")


def main():
    print("=== OAuth2 – Échange de code contre access_token (GitHub) ===\n")
    if not CLIENT_ID or not CLIENT_SECRET:
        print("Erreur : GITHUB_CLIENT_ID ou GITHUB_CLIENT_SECRET manquant dans le fichier .env")
        return

    print("1) Dans votre navigateur, allez sur l'URL d'autorisation décrite dans le README.")
    print("2) Connectez-vous à GitHub, autorisez l'application.")
    print("3) Copiez la valeur du paramètre 'code' présent dans l'URL de redirection.\n")

    code = input("Collez ici votre code OAuth (sans 'code=') : ").strip()

    if not code:
        print("Aucun code fourni. Abandon.")
        return

    # Échange du code contre un access_token
    print("\n=== Étape 1 : échange du code contre un access_token ===")
    token_resp = requests.post(
        "https://github.com/login/oauth/access_token",
        headers={"Accept": "application/json"},
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "code": code,
            "redirect_uri": REDIRECT_URI,
        },
    )

    if token_resp.status_code != 200:
        print(f"Erreur HTTP lors de la récupération du token : {token_resp.status_code}")
        print(token_resp.text)
        return

    token_data = token_resp.json()
    print("Réponse brute du serveur de tokens :")
    print(token_data)

    access_token = token_data.get("access_token")
    if not access_token:
        print("\nAucun access_token dans la réponse. Le code a peut-être déjà été utilisé ou est invalide.")
        return

    # Appel de l'API GitHub /user
    print("\n=== Étape 2 : appel de l'API GitHub /user avec l'access_token ===")
    user_resp = requests.get(
        "https://api.github.com/user",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    print(f"Code HTTP : {user_resp.status_code}")
    print("Réponse JSON :")
    print(user_resp.json())

    print("\nConclusion : avec ce token, l'application peut agir au nom de l'utilisateur.")


if __name__ == "__main__":
    main()
