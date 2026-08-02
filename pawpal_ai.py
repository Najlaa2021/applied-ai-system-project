import logging
import os
from typing import Optional

try:
    import openai
except ImportError as exc:
    raise ImportError(
        "The openai package is required for PawPal AI. Install it with `pip install openai`."
    ) from exc

from pawpal_system import Owner, Task

logging.basicConfig(
    filename="pawpal_ai.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


class PawPalAIError(Exception):
    pass


class PawPalRetriever:
    def __init__(self, owner: Owner):
        self.owner = owner

    def retrieve_context(self) -> str:
        lines = [
            f"Owner: {self.owner.name}",
            f"Available minutes today: {self.owner.availability_minutes}",
        ]
        if self.owner.preferred_time_window:
            lines.append(f"Preferred time window: {self.owner.preferred_time_window}")

        if not self.owner.pets:
            lines.append("No pets have been added yet.")
            return "\n".join(lines)

        for pet in self.owner.pets:
            lines.append(f"Pet: {pet.name} ({pet.species}, age {pet.age})")
            if pet.preferences:
                lines.append(f"  Preferences: {', '.join(pet.preferences)}")
            else:
                lines.append("  Preferences: none")

            if not pet.tasks:
                lines.append("  Tasks: none")
                continue

            lines.append("  Tasks:")
            for task in pet.tasks:
                status = "completed" if task.completed else "pending"
                frequency = task.frequency or "once"
                description = task.description or "no description"
                lines.append(
                    f"    - {task.title}: {task.duration_minutes} min, priority={task.priority}, frequency={frequency}, status={status}, description={description}"
                )

        return "\n".join(lines)


class PawPalAssistant:
    def __init__(self, model: str = "gpt-3.5-turbo"):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise PawPalAIError(
                "OpenAI API key not found. Set OPENAI_API_KEY in your environment."
            )
        openai.api_key = api_key
        self.model = model

    def answer_question(self, question: str, context: str) -> str:
        if not question.strip():
            raise PawPalAIError("Please enter a question for PawPal.")

        prompt = (
            "You are PawPal+, a helpful pet-care planning assistant. "
            "Use the owner and pet task context below to answer the user question directly. "
            "Do not invent details outside the provided context."
        )
        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ]

        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=messages,
                temperature=0.3,
            )
            choice = response.choices[0]
            if isinstance(choice, dict):
                answer = choice["message"]["content"].strip()
            else:
                answer = choice.message["content"].strip()
            logging.info("PawPal AI question=%s answer=%s", question, answer)
            return answer
        except Exception as exc:
            logging.exception("PawPal AI request failed")
            raise PawPalAIError(f"AI request failed: {exc}") from exc
