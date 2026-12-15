from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2AuthorizationCodeBearer
from pydantic import BaseModel
from bedrock_client import extract_entities
import jwt
from jwt import PyJWKClient


COGNITO_REGION = "us-east-1"
USER_POOL_ID = "us-east-1_tugPx3a3y"
CLIENT_ID = "18ecc07asj0s4nagct7f3knlt"

COGNITO_DOMAIN = (
    "https://us-east-1tugpx3a3y.auth.us-east-1.amazoncognito.com"
)

ISSUER = (
    f"https://cognito-idp.{COGNITO_REGION}.amazonaws.com/{USER_POOL_ID}"
)

oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl=f"{COGNITO_DOMAIN}/oauth2/authorize",
    tokenUrl=f"{COGNITO_DOMAIN}/oauth2/token",
    scopes={
        "openid": "OpenID Connect",
        "email": "Access to email",
    },
)

app = FastAPI(
    swagger_ui_init_oauth={
        "clientId": CLIENT_ID,
        "usePkceWithAuthorizationCodeGrant": True,
    }
)

jwks_url = f"{ISSUER}/.well-known/jwks.json"
jwks_client = PyJWKClient(jwks_url)


def verify_token(token: str):
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=ISSUER,
            options={"verify_aud": False},
        )

        if payload.get("token_use") != "access":
            raise HTTPException(
                status_code=401,
                detail="Invalid token type",
            )

        if payload.get("client_id") != CLIENT_ID:
            raise HTTPException(
                status_code=401,
                detail="Invalid client",
            )

           return payload

        except jwt.PyJWTError:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired token",
        )
        
class TextRequest(BaseModel):
    text: str

@app.get("/")
def home():
    return {
        "message": "Welcome to  Entity Extraction  API"
    }
@app.get("/health")
def health():
    return{"status": "App is healthy"}
    

@app.post("/extract")
def extract(
    request: TextRequest,
    token: str = Depends(oauth2_scheme)
):
    verify_token(token)

    result = extract_entities(request.text)

    return {
        "entities": result
    }



    #Entity extraction project
    #Deveopment branch change
