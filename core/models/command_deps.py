from dependency_injector import containers, providers


class CommandDepsContainer(containers.DeclarativeContainer):

    embedding_model = providers.Object()
    vector_store = providers.Object()
    bucket = providers.Object()
    supabase = providers.Object()
    nosql = providers.Object()
