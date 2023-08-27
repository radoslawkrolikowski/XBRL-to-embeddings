from core.ports.command import Command
from core.Command.VectorizeAndInsertFiling import VectorizeAndInsertFiling
from core.models.command_deps import CommandDepsContainer


def create_command(event: dict, command_deps: CommandDepsContainer) -> Command:
    if event.get("obj_key", None):
        return VectorizeAndInsertFiling(
            command_deps.embedding_model,
            vector_store=command_deps.vector_store,
            bucket=command_deps.bucket,
            event=event,
        )