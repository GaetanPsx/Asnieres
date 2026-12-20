import logging

from typing import Annotated

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, StringConstraints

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
    question: Annotated[str, StringConstraints(strict=True, strip_whitespace=True, min_length=1)]


class ChatSource(BaseModel):
    numero: int
    section: str
    titre: str
    url: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[ChatSource]
    trouve: bool
    duree_s: float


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
def chat(request: ChatRequest) -> ChatResponse:
    try:
        resultat = appeler_rag(request.question)
        return ChatResponse(
            answer=resultat["reponse"],
            sources=resultat["sources"],
            trouve=resultat["trouve"],
            duree_s=resultat["duree_s"],
        )
    except Exception as exc:
        logger.exception("Échec de l'appel au RAG")
        raise HTTPException(
            status_code=503,
            detail="Le service de réponse RAG est indisponible. Veuillez réessayer plus tard.",
        ) from exc
