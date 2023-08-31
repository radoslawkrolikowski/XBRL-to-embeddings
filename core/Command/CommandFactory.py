from core.ports.command import Command
from core.Command.VectorizeAndInsertFiling import VectorizeAndInsertFiling
from core.Command.VectorizeAndSearchQuestion import VectorizeAndSearchQuestion
from core.Command.BulkVectorizeAndInsertFiling import BulkVectorizeAndInsertFiling
from core.models.command_deps import CommandDepsContainer


def create_command(event: dict, command_deps: CommandDepsContainer) -> Command:
    if event.get("obj_keys", None):
        return VectorizeAndInsertFiling(
            command_deps.embedding_model,
            vector_store=command_deps.vector_store,
            bucket=command_deps.bucket,
            event=event,
        )
    elif event.get("question", None):
        return VectorizeAndSearchQuestion(
            command_deps.embedding_model,
            vector_store=command_deps.vector_store,
            bucket=command_deps.bucket,
            event=event,
        )
    elif event.get("CIK", None):
        return BulkVectorizeAndInsertFiling(
            command_deps.embedding_model,
            vector_store=command_deps.vector_store,
            bucket=command_deps.bucket,
            event=event,
        )
    else:
        raise ValueError(f"Could not find a command for provided event: {event}")