"""Scenario tests for the deterministic diagnosis engine (Phase 2)."""

import pytest

from app.core.config import get_settings
from app.domain.graph import load_graph, to_engine_graph
from app.engine import bkt, kst, metacog
from app.engine.config import DEFAULT_CONFIG as CFG
from app.engine.selector import SelectionState, record_answer, select_next
from app.engine.stopping import should_stop
from app.engine.types import Verdict

PARAMS = bkt.BktParams.default()


@pytest.fixture(scope="module")
def graph():
    return to_engine_graph(load_graph(get_settings().domain_path))


@pytest.fixture
def prior(graph):
    return {c: CFG.p_init for c in graph.concepts}


def answer(graph, mastery, observed, concept, verdict):
    """Record one graded answer: BKT update, then propagation."""
    mastery = dict(mastery)
    mastery[concept] = bkt.update(mastery[concept], verdict, PARAMS)
    observed.add(concept)
    return kst.propagate(graph, mastery, concept, observed)


# ---------- BKT ----------


def test_bkt_example_values():
    params = bkt.BktParams(p_init=0.3, p_learn=0.0, p_guess=0.2, p_slip=0.1)
    p = 0.5
    assert bkt.update(p, Verdict.CORRECT, params) == pytest.approx(0.818, abs=1e-3)
    assert bkt.update(p, Verdict.INCORRECT, params) == pytest.approx(0.111, abs=1e-3)
    assert bkt.update(p, Verdict.PARTIAL, params) == pytest.approx(0.323, abs=1e-3)


def test_one_correct_free_text_answer_resolves_from_prior():
    assert bkt.update(CFG.p_init, Verdict.CORRECT, PARAMS) >= CFG.high


def test_partial_leans_toward_incorrect():
    p = 0.5
    right = bkt.update(p, Verdict.CORRECT, PARAMS)
    wrong = bkt.update(p, Verdict.INCORRECT, PARAMS)
    partial = bkt.update(p, Verdict.PARTIAL, PARAMS)
    assert wrong < partial < (right + wrong) / 2


def test_repeated_correct_answers_converge_high():
    p = CFG.p_init
    for _ in range(3):
        p = bkt.update(p, Verdict.CORRECT, PARAMS)
    assert p >= CFG.high


# ---------- KST propagation ----------


def test_failing_entropy_lowers_information_gain(graph, prior):
    m, changes = answer(graph, prior, set(), "entropy", Verdict.INCORRECT)
    assert m["information_gain"] < prior["information_gain"]
    assert m["decision_tree"] < prior["decision_tree"]
    # Decays with distance.
    drop_ig = prior["information_gain"] - m["information_gain"]
    drop_dt = prior["decision_tree"] - m["decision_tree"]
    assert drop_ig > drop_dt
    assert any(c.reason == "prereq_down:entropy" for c in changes)


def test_knowing_logistic_regression_raises_its_prerequisites(graph, prior):
    m = dict(prior)
    m["logistic_regression"] = 0.9
    m, _ = kst.propagate(graph, m, "logistic_regression", {"logistic_regression"})
    for prereq in ("sigmoid", "linear_regression", "log_loss_cross_entropy"):
        assert m[prereq] > prior[prereq]


def test_known_topic_raises_its_subtopics(graph, prior):
    m = dict(prior)
    m["logistic_regression"] = 0.9
    m, _ = kst.propagate(graph, m, "logistic_regression", {"logistic_regression"})
    # decision_boundary is a subtopic but not a prerequisite.
    assert m["decision_boundary"] > prior["decision_boundary"]


def test_propagation_does_not_override_directly_observed(graph, prior):
    m = dict(prior)
    m["information_gain"] = 0.85
    observed = {"information_gain"}
    m, _ = answer(graph, m, observed, "entropy", Verdict.INCORRECT)
    assert m["information_gain"] == 0.85


def test_subtopics_raise_failed_topic_only_partially(graph, prior):
    """Fails the big question but knows the details → somewhat known, never fully."""
    observed: set[str] = set()
    m, _ = answer(graph, prior, observed, "logistic_regression", Verdict.INCORRECT)
    failed = m["logistic_regression"]
    for sub in ("sigmoid", "decision_boundary", "odds_log_odds", "softmax_multiclass"):
        for _ in range(2):
            m, _ = answer(graph, m, observed, sub, Verdict.CORRECT)
    assert m["logistic_regression"] > failed
    assert m["logistic_regression"] <= CFG.topic_cap_from_subtopics
    assert m["logistic_regression"] < CFG.high


# ---------- Metacognition ----------


@pytest.mark.parametrize(
    ("confidence", "verdict", "expected"),
    [
        (5, Verdict.CORRECT, "known"),
        (4, Verdict.INCORRECT, "misconception"),
        (4, Verdict.PARTIAL, "misconception"),
        (3, Verdict.CORRECT, "hidden"),
        (3, Verdict.INCORRECT, "unknown"),
        (1, Verdict.CORRECT, "hidden"),
    ],
)
def test_metacog_classification(confidence, verdict, expected):
    assert metacog.classify(confidence, verdict) == expected


def test_metacog_rejects_out_of_range():
    with pytest.raises(ValueError):
        metacog.classify(6, Verdict.CORRECT)


def test_inferred_status_only_for_clear_inferences():
    assert metacog.inferred_status(0.9) == "known"
    assert metacog.inferred_status(0.1) == "unknown"
    assert metacog.inferred_status(0.5) == "not_assessed"


# ---------- Ordering ----------


def test_topological_order_respects_prerequisites(graph):
    order = kst.topological_order(graph)
    pos = {c: i for i, c in enumerate(order)}
    for c in graph.concepts:
        assert all(pos[p] < pos[c] for p in graph.prereqs[c])


def test_outer_fringe(graph, prior):
    m = dict(prior)
    m["entropy"] = 0.9
    fringe = kst.outer_fringe(graph, m)
    assert "information_gain" in fringe  # only prerequisite (entropy) is known
    assert "decision_tree" not in fringe  # information_gain is not known yet


# ---------- Selection and stopping ----------


def test_first_question_is_a_big_topic(graph, prior):
    target = {c: 1.0 for c in graph.concepts}
    first = select_next(graph, prior, target, SelectionState())
    assert graph.level[first] == "topic"


def test_wrong_topic_drills_into_its_parts(graph, prior):
    target = {c: 1.0 for c in graph.concepts}
    state = SelectionState()
    m, _ = answer(graph, prior, set(), "logistic_regression", Verdict.INCORRECT)
    record_answer(state, "logistic_regression", Verdict.INCORRECT)
    nxt = select_next(graph, m, target, state)
    parts = set(graph.subtopics["logistic_regression"]) | set(graph.prereqs["logistic_regression"])
    assert nxt in parts


def test_correct_topic_moves_on_to_another_topic(graph, prior):
    target = {c: 1.0 for c in graph.concepts}
    state = SelectionState()
    observed: set[str] = set()
    m = prior
    for _ in range(2):
        m, _ = answer(graph, m, observed, "logistic_regression", Verdict.CORRECT)
        record_answer(state, "logistic_regression", Verdict.CORRECT)
    nxt = select_next(graph, m, target, state)
    assert graph.level[nxt] == "topic" and nxt != "logistic_regression"


def test_stops_at_question_limit(graph, prior):
    target = {c: 1.0 for c in graph.concepts}
    state = SelectionState(questions_asked=CFG.max_questions)
    stop, reason = should_stop(prior, target, state, "entropy")
    assert stop and reason == "question_limit"


def test_full_session_with_oracle_learner(graph, prior):
    """A learner who knows exactly the linear-regression family plus its foundations."""
    known = {
        "linear_regression", "ols_normal_equation", "linear_regression_gd",
        "linear_regression_assumptions", "supervised_learning", "mse", "loss_function",
        "vectors_matrices", "gradient_descent", "derivatives_gradients",
    }  # fmt: skip
    target = {c: 1.0 for c in graph.concepts}
    state = SelectionState()
    observed: set[str] = set()
    m = prior
    asked = []
    while True:
        nxt = select_next(graph, m, target, state)
        stop, _ = should_stop(m, target, state, nxt)
        if stop:
            break
        verdict = Verdict.CORRECT if nxt in known else Verdict.INCORRECT
        m, _ = answer(graph, m, observed, nxt, verdict)
        record_answer(state, nxt, verdict)
        asked.append(nxt)

    assert len(asked) <= CFG.max_questions
    assert graph.level[asked[0]] == "topic"
    # Directly asked concepts are classified on the right side of 0.5.
    for c in asked:
        assert (m[c] > 0.5) == (c in known), c
