from core.ports.command import Command
from core.Command.VectorizeAndInsertFiling import VectorizeAndInsertFiling
from core.Command.VectorizeAndSearchQuestion import VectorizeAndSearchQuestion
from core.Command.BulkVectorizeAndInsertFiling import BulkVectorizeAndInsertFiling
from core.models.command_deps import CommandDepsContainer

import json


def create_command(event: dict, command_deps: CommandDepsContainer) -> Command:
    # Process the SQS messages
    if event.get("Records"):
        records = event.get("Records")
        if len(records) > 0:
            event = {}
            body = records[0].get("body")
            bodyJson = json.loads(body)

            if bodyJson.get("obj_keys"):
                event["obj_keys"] = bodyJson.get("obj_keys")

            if bodyJson.get("CIK"):
                event["CIK"] = bodyJson.get("CIK")

    if event.get("obj_keys", None):
        return VectorizeAndInsertFiling(
            command_deps.embedding_model,
            vector_store=command_deps.vector_store,
            bucket=command_deps.bucket,
            supabase=command_deps.supabase,
            nosql=command_deps.nosql,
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
            supabase=command_deps.supabase,
            nosql=command_deps.nosql,
            event=event,
        )
    else:
        raise ValueError(f"Could not find a command for provided event: {event}")