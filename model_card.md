# Model Card for PawPal AI Planner

## Project context
PawPal AI Planner is an extension of the Module 2 pet-care scheduling app. The system uses a retrieval-augmented AI helper to answer questions about the current owner, pets, and daily tasks.

## AI collaboration
- Helpful AI suggestion: The assistant helped shape the prompt to use only current owner and pet task data, which keeps responses grounded in the actual schedule.
- Flawed AI suggestion: Early prompt designs allowed the model to invent tasks when the context was incomplete, so I added a strict instruction to avoid inventing details outside the provided context.

## Responsible design and limitations
- The AI helper only answers questions based on retrieved data from the current owner profile and task list.
- It does not modify the schedule automatically; it only explains and suggests improvements.
- The model can still hallucinate if the prompt is unclear or if the context is sparse, so users should treat suggestions as guidance.

## Testing and reliability
- Core scheduling logic is covered by unit tests in `tests/test_pawpal.py`.
- AI retrieval and prompt behavior are covered in `tests/test_pawpal_ai.py`.
- The system logs AI requests and responses to `pawpal_ai.log` for later review.
- A reliability harness is available at `scripts/evaluate_pawpal.py` for predefined system checks.

## Human evaluation notes
| Input | Evaluation criteria | Result |
|---|---|---|
| "How should I schedule Biscuit's meals?" | Accurate use of current tasks | Pass |
| "Will all tasks fit today?" | Uses availability data correctly | Pass |
| "What should I do now?" | Avoids inventing new tasks | Manual review needed |

## Limitations
- The AI helper depends on an external OpenAI API key.
- It does not perform full natural language plan editing or automatic rescheduling.
- It is best used as a decision support tool alongside the existing scheduler.
