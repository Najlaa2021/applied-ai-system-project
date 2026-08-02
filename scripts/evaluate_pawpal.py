import os
import sys
from datetime import date, datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pawpal_ai import PawPalAIError, PawPalAssistant, PawPalRetriever
from pawpal_system import Owner, Pet, Scheduler, Task


class EvaluationResult:
    def __init__(self, name: str, passed: bool, details: str = ""):
        self.name = name
        self.passed = passed
        self.details = details


def run_tests() -> list[EvaluationResult]:
    results: list[EvaluationResult] = []

    # Test 1: Schedule generation orders high priority first.
    owner = Owner(name="Test", availability_minutes=120)
    pet = Pet(name="Mochi", species="dog")
    owner.add_pet(pet)
    pet.add_task(Task(title="Low priority", duration_minutes=10, priority="low"))
    pet.add_task(Task(title="High priority", duration_minutes=10, priority="high"))
    scheduler = Scheduler(owner)
    scheduled = scheduler.schedule(date(2026, 1, 2))
    expected_order = ["High priority", "Low priority"]
    actual_order = [task.title for task in scheduled]
    results.append(
        EvaluationResult(
            name="Schedule ordering",
            passed=actual_order == expected_order,
            details=f"expected={expected_order} actual={actual_order}",
        )
    )

    # Test 2: Conflict detection finds duplicate time slots.
    task1 = Task(title="Feeding", duration_minutes=10, scheduled_time=datetime(2026, 1, 1, 8, 30))
    task2 = Task(title="Grooming", duration_minutes=20, scheduled_time=datetime(2026, 1, 1, 8, 30))
    conflicts = scheduler.detect_conflicts([task1, task2])
    results.append(
        EvaluationResult(
            name="Conflict detection",
            passed=len(conflicts) == 1,
            details=f"conflicts={conflicts}",
        )
    )

    # Test 3: Retriever context includes pets and tasks.
    retriever = PawPalRetriever(owner)
    context = retriever.retrieve_context()
    results.append(
        EvaluationResult(
            name="RAG context retrieval",
            passed="Mochi" in context and "High priority" in context and "available minutes" in context.lower(),
            details=f"context={context}",
        )
    )

    # Test 4: AI guardrail checks missing API key.
    if "OPENAI_API_KEY" in __import__("os").environ:
        del __import__("os").environ["OPENAI_API_KEY"]
    try:
        PawPalAssistant()
        results.append(
            EvaluationResult(
                name="AI guardrail: missing API key",
                passed=False,
                details="Expected PawPalAIError when OPENAI_API_KEY is missing.",
            )
        )
    except PawPalAIError:
        results.append(
            EvaluationResult(
                name="AI guardrail: missing API key",
                passed=True,
                details="PawPalAIError raised as expected.",
            )
        )

    return results


def main() -> None:
    results = run_tests()
    passed = sum(1 for result in results if result.passed)
    total = len(results)
    print(f"PawPal evaluation results: {passed}/{total} tests passed")
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        print(f"[{status}] {result.name}: {result.details}")

    if passed == total:
        print("All reliability checks passed.")
    else:
        print("Some reliability checks failed. Review the details above.")


if __name__ == "__main__":
    main()
