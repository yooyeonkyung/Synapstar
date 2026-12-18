from dataclasses import dataclass


@dataclass(frozen=True)
class EngineConfig:
    # BKT defaults (per-concept values in bkt_params override these)
    p_init: float = 0.3
    p_learn: float = 0.0  # no learning during diagnosis
    p_guess: float = 0.1  # free-text answers are hard to guess
    p_slip: float = 0.1
    # Partial credit leans toward incorrect: w * P(L|correct) + (1 - w) * P(L|wrong)
    partial_weight: float = 0.3

    # A concept is "resolved" when its mastery is confidently low or high.
    low: float = 0.2
    high: float = 0.75

    # Prerequisite (KST) propagation
    prereq_strength: float = 0.5  # pull applied to direct neighbours
    depth_decay: float = 0.5  # multiplier per extra hop
    max_depth: int = 3

    # Topic/subtopic hierarchy propagation
    topic_to_subtopic: float = 0.6  # a known topic raises its subtopics
    subtopic_to_topic: float = 0.3  # known subtopics raise their topic, only partially
    topic_cap_from_subtopics: float = 0.6  # parts alone cannot make a topic "known"

    # Session limits
    max_questions: int = 15
    max_asks_per_concept: int = 2
    max_drill_depth: int = 2  # topic -> its parts; keeps breadth across topics

    # Metacognition: confidence on a 1-5 scale; 4-5 counts as confident
    confident_min: int = 4


DEFAULT_CONFIG = EngineConfig()
