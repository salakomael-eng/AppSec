import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse
from dotenv import load_dotenv
import requests

# Chargement des variables d'environnement
load_dotenv()

CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://127.0.0.1:8000/callback")

app = FastAPI()


@app.get("/", response_class=HTMLResponse)
def index():
    return """
    <html>
      <body>
        <h1>OAuth2 Demo – GitHub Login</h1>
        <p>Cette petite application démontre le flux OAuth2 "Authorization Code".</p>
        <a href="/login">Se connecter avec GitHub</a>
      </body>
    </html>
    """


@app.get("/login")
def login():
    github_auth_url = (
        "https://github.com/login/oauth/authorize"
        f"?client_id={CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        "&scope=read:user"
    )
    return RedirectResponse(github_auth_url)


@app.get("/callback", response_class=HTMLResponse)
def callback(code: str):
    # Échange du code contre un access_token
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
    token_data = token_resp.json()
    access_token = token_data.get("access_token")

    if not access_token:
        return HTMLResponse(
            f"<h1>Erreur lors de la récupération du token</h1><pre>{token_data}</pre>",
            status_code=400,
        )

    # Appel de l'API GitHub /user
    user_resp = requests.get(
        "https://api.github.com/user",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    user_data = user_resp.json()

    return f"""
    <html>
      <body>
        <h1>Connexion réussie via OAuth2 🎉</h1>
        <p>Utilisateur GitHub : <strong>{user_data.get('login')}</strong></p>
        <img src="{user_data.get('avatar_url')}" width="100" />
        <h2>Données complètes :</h2>
        <pre>{user_data}</pre>
      </body>
    </html>
    """


@app.get("/steal", response_class=HTMLResponse)
def steal(code: str):
    # Route utilisée pour démontrer une attaque de vol de code OAuth
    print(f"[ATTACKER] Code OAuth volé : {code}")
    return f"""
    <html>
      <body>
        <h1>Un attaquant a reçu votre code OAuth 😈</h1>
        <p>Code reçu : <code>{code}</code></p>
        <p>Ce code peut maintenant être échangé contre un access_token si l'attaquant possède le client_secret.</p>
      </body>
    </html>
    """
