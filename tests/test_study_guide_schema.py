"""Tests for study guide schema validation."""

from lecture_mvp.models import StudyGuide


def test_study_guide_validates_topic_grouped_payload() -> None:
    guide = StudyGuide.model_validate(
        {
            "title": "Stochastic Processes Lecture 3",
            "overview": "This lecture covers Markov chains and renewal processes.",
            "topics": [
                {
                    "name": "Markov Chains",
                    "summary": "We study discrete-time Markov chains and transition probabilities.",
                    "key_concepts": [
                        {
                            "name": "Markov property",
                            "explanation": (
                                "The future depends on the present only via "
                                r"\( P(X_{n+1}=j \mid X_n=i) \)."
                            ),
                            "page_refs": [1],
                        }
                    ],
                    "definitions": [
                        {
                            "term": "Transition probability",
                            "definition": r"\( P(X_{n+1}=j \mid X_n=i) \) gives the one-step transition probability.",
                            "page_refs": [1],
                        }
                    ],
                    "practice_questions": [
                        {
                            "question": (
                                "For the transition matrix "
                                r"\( P = \begin{pmatrix} 0.2 & 0.8 \\ 0.5 & 0.5 \end{pmatrix} \), "
                                r"compute \( P^2 \)."
                            ),
                            "difficulty": "medium",
                            "hint": "Multiply the matrix by itself.",
                        }
                    ],
                }
            ],
            "source_file": "lecture3.pdf",
        }
    )

    assert guide.title == "Stochastic Processes Lecture 3"
    assert len(guide.topics) == 1
    assert len(guide.topics[0].practice_questions) == 1
