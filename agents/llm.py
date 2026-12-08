from langchain_ollama import ChatOllama


from config.settings import settings


def get_llm():
    return ChatOllama(
        model=settings.ollama_model,
        base_url=str(settings.ollama_base_url).rstrip("/"),
        temperature=0,
        num_ctx=4096,
        client_kwargs={"timeout": settings.ollama_timeout_seconds},
    )
