"""API FastAPI du chatbot RAG : interface web, API JSON/SSE, API compatible OpenAI (Open WebUI) et métriques."""
import json
import logging
import secrets
import threading
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel, ConfigDict, Field

from . import __version__, metrics
from .config import Settings, get_settings
from .pipeline import RagPipeline

log = logging.getLogger("rag")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
STATIC = Path(__file__).parent / "static"


MAX_QUESTION = 2000


class AskRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)  # longueur vérifiée après suppression des espaces

    question: str = Field(..., min_length=2, max_length=MAX_QUESTION)
    top_k: int | None = Field(None, ge=1, le=10)
    history: list[dict] = Field(default_factory=list, max_length=20)


class ChatMessage(BaseModel):
    role: str
    content: str | list[dict] | None = None


class ChatRequest(BaseModel):
    """Requête OpenAI /v1/chat/completions (les champs non utilisés, comme model ou temperature, sont ignorés)."""
    messages: list[ChatMessage] = Field(..., min_length=1, max_length=100)
    stream: bool = False


class State:
    """État partagé : pipeline et avancement de l'indexation."""

    def __init__(self):
        self.pipeline: RagPipeline | None = None
        self.status = "démarrage"
        self.error: str | None = None


def _bootstrap(state: State, settings: Settings, factory, attempts: int = 60, delay: float = 5.0):
    """Prépare la connexion, les modèles et l'index en arrière-plan, pour que l'API réponde tout de suite à /health.
    ChromaDB ou Ollama peuvent démarrer après l'API : on réessaie pendant quelques minutes."""
    for attempt in range(1, attempts + 1):
        try:
            if state.pipeline is None:
                state.status = "connexion à ChromaDB et Ollama"
                state.pipeline = factory()
            pipeline = state.pipeline
            if settings.auto_pull:
                state.status = "téléchargement des modèles"
                pulled = pipeline.llm.ensure_models(settings.embed_model, settings.llm_model)
                if pulled:
                    log.info("Modèles téléchargés : %s", pulled)
            if settings.auto_ingest and pipeline.store.count() == 0:
                state.status = "indexation du corpus"
                pipeline.ingest()
            metrics.INDEX_CHUNKS.set(pipeline.store.count())
            state.status, state.error = "prêt", None
            return
        except Exception as exc:  # l'API reste disponible ; l'erreur est visible sur /health
            log.warning("Initialisation impossible (tentative %d/%d) : %s", attempt, attempts, exc)
            state.error = f"{exc} (tentative {attempt}/{attempts})"
            if attempt == attempts:
                state.status = "erreur"
                return
            time.sleep(delay)


def create_app(settings: Settings | None = None, pipeline: RagPipeline | None = None, bootstrap: bool = True) -> FastAPI:
    settings = settings or get_settings()
    state = State()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        state.pipeline = pipeline
        if bootstrap:
            threading.Thread(target=_bootstrap, args=(state, settings, lambda: RagPipeline(settings)), daemon=True).start()
        else:
            state.pipeline = pipeline or RagPipeline(settings)
            state.status = "prêt"
        yield

    app = FastAPI(title="RAG IUT de Colmar", version=__version__, lifespan=lifespan)
    app.state.rag = state
    if settings.cors_origins:
        app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins.split(","),
                           allow_methods=["GET", "POST"], allow_headers=["*"])
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    def ready_pipeline() -> RagPipeline:
        if state.pipeline is None or state.status != "prêt":
            raise HTTPException(503, detail=f"Service en cours d'initialisation : {state.status}"
                                + (f" ({state.error})" if state.error else ""))
        return state.pipeline

    def check_key(authorization: str | None):
        if settings.api_key:
            token = (authorization or "").removeprefix("Bearer ").strip()
            if not _same_secret(token, settings.api_key):
                raise HTTPException(401, detail="Clé d'API invalide")

    # --- Pages et supervision ------------------------------------------------------------------------

    @app.get("/", include_in_schema=False)
    def index():
        # Revalidation systématique : après une mise à jour, le navigateur charge les nouveaux ?v= du CSS et du JS.
        return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})

    @app.get("/health")
    def health():
        p, chunks, error = state.pipeline, 0, state.error
        if p is not None:
            try:
                chunks = p.store.count()
            except Exception as exc:  # ChromaDB injoignable après le démarrage : service dégradé
                error = f"ChromaDB : {exc}"
        degraded = state.status == "erreur" or (state.status == "prêt" and error is not None)
        body = {"status": state.status, "error": error, "version": __version__,
                "llm_model": settings.llm_model, "embed_model": settings.embed_model, "top_k": settings.top_k,
                "chunks": chunks, "last_ingest": p.last_ingest if p else None}
        return JSONResponse(body, status_code=503 if degraded else 200)

    @app.get("/metrics", include_in_schema=False)
    def prometheus_metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

    @app.get("/api/documents")
    def documents():
        p = ready_pipeline()
        docs: dict[str, dict] = {}
        for item in p.store.all():
            m = item["metadata"]
            d = docs.setdefault(m["source"], {"source": m["source"], "title": m["title"], "category": m["category"], "chunks": 0})
            d["chunks"] += 1
        return sorted(docs.values(), key=lambda d: d["source"])

    @app.post("/api/reindex")
    def reindex(x_admin_token: str | None = Header(None)):
        if not settings.admin_token or not _same_secret(x_admin_token or "", settings.admin_token):
            raise HTTPException(403, detail="Réindexation réservée à l'administrateur (ADMIN_TOKEN)")
        p = ready_pipeline()
        stats = p.ingest()  # l'index reste utilisable pendant la réindexation
        metrics.INDEX_CHUNKS.set(p.store.count())
        return stats

    # --- API du chatbot ------------------------------------------------------------------------------

    @app.post("/api/ask")
    def ask(req: AskRequest):
        p = ready_pipeline()
        result = p.ask(req.question, req.top_k, req.history)
        metrics.observe(result, "ask")
        return result

    @app.post("/api/ask/stream")
    def ask_stream(req: AskRequest):
        p = ready_pipeline()

        def events():
            try:
                for event in p.ask_stream(req.question, req.top_k, req.history):
                    if event["type"] == "done":
                        metrics.observe(event, "stream")
                    yield f"event: {event['type']}\ndata: {_json(event)}\n\n"
            except Exception as exc:
                log.exception("Erreur pendant la génération")
                yield f"event: error\ndata: {_json({'detail': str(exc)})}\n\n"

        return StreamingResponse(events(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    # --- API compatible OpenAI (pour Open WebUI) -------------------------------------------------------

    @app.get("/v1/models")
    def openai_models(authorization: str | None = Header(None)):
        check_key(authorization)
        return {"object": "list", "data": [{"id": settings.rag_model_name, "object": "model",
                                            "created": 0, "owned_by": "iut-colmar"}]}

    @app.post("/v1/chat/completions")
    def openai_chat(body: ChatRequest, authorization: str | None = Header(None)):
        # Route synchrone : FastAPI l'exécute dans un thread, la génération ne bloque pas les autres requêtes.
        check_key(authorization)
        messages = [{"role": m.role, "content": _text(m.content)} for m in body.messages]
        users = [m for m in messages if m["role"] == "user" and m["content"].strip()]
        if not users:
            raise HTTPException(400, detail="Aucun message utilisateur")
        question = users[-1]["content"].strip()
        if len(question) > MAX_QUESTION:
            raise HTTPException(400, detail=f"Question trop longue ({MAX_QUESTION} caractères au maximum)")
        p = ready_pipeline()
        history = [m for m in messages[:-1] if m["role"] in {"user", "assistant"}]
        cid, created = f"chatcmpl-{uuid.uuid4().hex[:24]}", int(time.time())
        name = settings.rag_model_name

        # Tâches annexes d'Open WebUI (titre, tags, suggestions…) : un seul message, préfixe « ### Task: » et
        # balise <chat_history>. Elles vont au LLM sans RAG ; toute autre question passe par le RAG.
        if _is_webui_task(messages):
            answer, _ = p.llm.chat([m for m in messages if m["role"] in {"system", "user", "assistant"}])
            return _completion(cid, created, name, answer) if not body.stream else StreamingResponse(
                _sse_once(cid, created, name, answer), media_type="text/event-stream")

        if not body.stream:
            result = p.ask(question, history=history)
            metrics.observe(result, "openai")
            return _completion(cid, created, name, result["answer"] + _sources_md(result))

        def chunks():
            yield _sse(cid, created, name, {"role": "assistant", "content": ""})
            try:
                for event in p.ask_stream(question, history=history):
                    if event["type"] == "token":
                        yield _sse(cid, created, name, {"content": event["text"]})
                    elif event["type"] == "done":
                        metrics.observe(event, "openai")
                        yield _sse(cid, created, name, {"content": _sources_md(event)})
            except Exception as exc:
                log.exception("Erreur pendant la génération")
                yield _sse(cid, created, name, {"content": f"\n\n[Erreur du service RAG : {exc}]"})
            yield _sse(cid, created, name, {}, finish="stop")
            yield "data: [DONE]\n\n"

        return StreamingResponse(chunks(), media_type="text/event-stream")

    return app


def _same_secret(header_value: str, secret: str) -> bool:
    """Comparaison à temps constant. Les en-têtes HTTP arrivent décodés en latin-1 : on retrouve leurs octets
    bruts pour les comparer au secret encodé en UTF-8 (un secret avec accents fonctionne, sans erreur 500)."""
    return secrets.compare_digest(header_value.encode("latin-1", "replace"), secret.encode())


def _json(obj) -> str:
    """JSON sur une seule ligne SSE : U+2028, U+2029 et U+0085 sont des fins de ligne pour certains lecteurs."""
    return (json.dumps(obj, ensure_ascii=False)
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029").replace("\x85", "\\u0085"))


def _is_webui_task(messages: list[dict]) -> bool:
    turns = [m for m in messages if m["role"] != "system"]
    return (len(turns) == 1 and turns[0]["role"] == "user"
            and turns[0]["content"].lstrip().startswith("### Task:") and "<chat_history>" in turns[0]["content"])


def _text(content) -> str:
    """Le contenu OpenAI peut être une chaîne ou une liste de parties {type: text, text: …}."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(part.get("text", "") for part in content if isinstance(part, dict) and part.get("type") == "text")
    return ""


def _sources_md(result: dict) -> str:
    if result.get("refused") or not result.get("sources"):
        return ""
    lines = ["", "", "---", "**Sources**"]
    for s in result["sources"]:
        mark = " ✓" if s["ref"] in result.get("cited", []) else ""
        lines.append(f"{s['ref']}. *{s['title']}* — {s['section']} (`{s['source']}`){mark}")
    return "\n".join(lines)


def _completion(cid: str, created: int, model: str, content: str) -> dict:
    return {"id": cid, "object": "chat.completion", "created": created, "model": model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}]}


def _sse(cid: str, created: int, model: str, delta: dict, finish: str | None = None) -> str:
    chunk = {"id": cid, "object": "chat.completion.chunk", "created": created, "model": model,
             "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
    return f"data: {_json(chunk)}\n\n"


def _sse_once(cid: str, created: int, model: str, content: str):
    yield _sse(cid, created, model, {"role": "assistant", "content": content})
    yield _sse(cid, created, model, {}, finish="stop")
    yield "data: [DONE]\n\n"

