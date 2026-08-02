import os

import pytest

from pawpal_ai import PawPalAIError, PawPalAssistant, PawPalRetriever
from pawpal_system import Owner, Pet, Task


def test_retriever_builds_owner_context():
    owner = Owner(name="Jordan", availability_minutes=180)
    pet = Pet(name="Mochi", species="dog")
    pet.add_task(Task(title="Feeding", duration_minutes=10, priority="high"))
    owner.add_pet(pet)

    retriever = PawPalRetriever(owner)
    context = retriever.retrieve_context()

    assert "Jordan" in context
    assert "Mochi" in context
    assert "Feeding" in context
    assert "priority=high" in context


def test_pawpal_assistant_requires_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(PawPalAIError, match="OpenAI API key not found"):
        PawPalAssistant()


def test_answer_question_calls_openai(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fake-key")

    class DummyResponse:
        def __init__(self):
            self.choices = [{"message": {"content": "This is a PawPal answer."}}]

    class DummyChatCompletion:
        @staticmethod
        def create(*args, **kwargs):
            return DummyResponse()

    import pawpal_ai

    monkeypatch.setattr(pawpal_ai.openai, "ChatCompletion", DummyChatCompletion)

    assistant = PawPalAssistant()
    answer = assistant.answer_question("What should I do?", "Context data")

    assert "PawPal answer" in answer
