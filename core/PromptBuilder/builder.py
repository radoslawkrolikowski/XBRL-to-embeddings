from core.ports.prompt_builder import PromptBuilder


class GenericQAPromptBuilder(PromptBuilder):
    def __new__(self, question: str, context: list[str]) -> str:
        context = [f'Context {i}:\n"{doc}"\n' for i, doc in enumerate(context)]
        context = "\n".join(context)
        return f"""Answer the question based on the context below. Keep the answer short and concise, use bullet points if possible. After each sentence add the context number used to compose the answer - use format [context number]. Respond "answer not found" if not sure about the answer.\n\n""" \
            + f"""{context}\n\n""" \
            + f"""Question:\n"{question}\n""""" 
