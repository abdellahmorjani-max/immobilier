# FastAPI Professional Project Structure

Structure de base pour un projet FastAPI professionnel.

## Arborescence

```text
.
|-- app/
|   |-- api/
|   |   `-- __init__.py
|   |-- core/
|   |   `-- __init__.py
|   |-- models/
|   |   `-- __init__.py
|   |-- schemas/
|   |   `-- __init__.py
|   |-- services/
|   |   `-- __init__.py
|   `-- main.py
|-- README.md
`-- requirements.txt
```

## Description

- `app/api` : routes et endpoints FastAPI.
- `app/core` : configuration globale, sécurité, utilitaires centraux.
- `app/models` : modèles SQLAlchemy.
- `app/schemas` : schémas Pydantic pour validation et sérialisation.
- `app/services` : logique métier, services applicatifs et composants ML.
- `app/main.py` : point d'entrée principal de l'application.

## Lancer le projet

```bash
uvicorn app.main:app --reload
```
