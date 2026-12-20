# Backend du Guichet Citoyen IA

Les commandes ci-dessous s’exécutent dans PowerShell, depuis le dossier `backend/`.

## Installer les dépendances

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
```

Si nécessaire, utilisez `py` à la place de `python` pour créer l’environnement. Les dépendances du RAG sont incluses dans `requirements.txt`. Les dépendances de développement servent aux tests.

## Démarrer PostgreSQL et préparer le corpus

Démarrez Docker Desktop. Pour réutiliser un conteneur déjà configuré, lancez `docker start rag-db`. Le RAG attend par défaut une base locale sur `127.0.0.1:5433`. Si les paramètres de votre base diffèrent, définissez `RAG_DB_URL` dans la session PowerShell qui lance l’indexation et FastAPI.

Si le conteneur n’existe pas encore, créez-le avec pgvector et un mot de passe local choisi pour cette base.

```powershell
$env:POSTGRES_PASSWORD = Read-Host 'Mot de passe PostgreSQL local'
$encodedPassword = [uri]::EscapeDataString($env:POSTGRES_PASSWORD)
$env:RAG_DB_URL = "postgresql://postgres:${encodedPassword}@127.0.0.1:5433/postgres?connect_timeout=5"
docker run -d --name rag-db -p 127.0.0.1:5433:5432 -e POSTGRES_PASSWORD -v rag-db-data:/var/lib/postgresql/data pgvector/pgvector:pg16
Remove-Item Env:POSTGRES_PASSWORD
```

Sur une base neuve, attendez que `docker exec rag-db pg_isready -U postgres` indique que PostgreSQL accepte les connexions. Récupérez ensuite le corpus municipal et indexez-le. Vous pouvez passer cette étape si la base contient déjà le corpus.

```powershell
.\venv\Scripts\python.exe ..\rag\scrape.py
.\venv\Scripts\python.exe ..\rag\ingest.py
.\venv\Scripts\python.exe ..\rag\index.py
```

## Démarrer Ollama

Si vous utilisez le conteneur existant, lancez `docker start asnieres-ollama` et vérifiez la présence de `ministral-3:3b` avec `docker exec asnieres-ollama ollama list`. Si nécessaire, téléchargez-le avec `docker exec asnieres-ollama ollama pull ministral-3:3b`.

Avec une installation locale d’Ollama, lancez l’application ou `ollama serve` dans un autre terminal, puis exécutez `ollama pull ministral-3:3b`. Le service doit répondre sur `http://127.0.0.1:11434`. Le premier appel RAG peut télécharger et charger les modèles de recherche et de classement.

## Démarrer FastAPI

```powershell
.\start.ps1
```

Si la politique PowerShell bloque les fichiers `.ps1`, lancez directement Uvicorn depuis `backend/`.

```powershell
.\venv\Scripts\python.exe -m uvicorn backend.app.main:app --app-dir .. --reload --reload-dir app --reload-dir ..\rag
```

L’API écoute sur `http://127.0.0.1:8000` et autorise le frontend local `http://localhost:4200`.

| Endpoint | Résultat |
| --- | --- |
| `GET /` | Identification du service |
| `GET /health` | HTTP 200 avec `{"status":"ok"}` lorsque FastAPI répond |
| `POST /chat` | Accepte `{"question":"Quels sont les horaires de la mairie ?"}` et renvoie `answer`, `sources`, `trouve` et `duree_s` |
| `GET /docs` | Documentation interactive et schémas de l’API |

Une question vide ou invalide produit un HTTP 422. Une recherche sans résultat produit un HTTP 200 avec `trouve: false` et `sources: []`. Si le moteur ne peut pas produire de réponse à cause d’une panne, l’API renvoie un HTTP 503 avec un message générique.

## Lancer les tests

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

Les tests simulent le RAG et peuvent tourner sans PostgreSQL ni Ollama.
