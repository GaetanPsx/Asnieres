import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

logger = logging.getLogger(__name__)
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str


def appeler_rag(question: str) -> dict:
    # Import tardif : /health et les tests restent indépendants du moteur RAG.
    from rag.rag import repondre

    return repondre(question)


@app.get("/")
def root():
    return {"message": "Backend Guichet Citoyen IA - Asnieres"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat(request: ChatRequest):
    try:
        resultat = appeler_rag(request.question)
        return {
            "answer": resultat["reponse"],
            "sources": resultat["sources"],
            "trouve": resultat["trouve"],
            "duree_s": resultat["duree_s"],
        }
    except Exception as exc:
        logger.exception("Échec de l'appel au RAG")
        raise HTTPException(
            status_code=503,
            detail="Le service de réponse RAG est indisponible. Veuillez réessayer plus tard.",
        ) from exc
