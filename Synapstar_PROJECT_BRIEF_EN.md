# Synapstar Project Brief

> This document defines the goals, requirements, architecture, and development phases of the Synapstar project.
> Use it as the primary reference during implementation. If you need to deviate from a decision recorded here, explain why and ask for confirmation first.

---

## 1. One-line summary

**Synapstar turns what I know into "my brain's constellation" and what I need to learn (a course or a job posting) into "target constellations," overlays them on one night sky, and uses an LLM agent that asks diagnostic questions to uncover what I don't know I don't know (unknown unknowns).**

## 2. Background and problem

- The biggest problem in learning is that **you don't know what you don't know**.
- Asking learners to write down what they know does not solve this.
  - You cannot write down concepts you have never heard of.
  - People often recognize a term without actually understanding it, and believe they "know" it.
- Therefore the learner's brain should not be entered manually. It should be **estimated by an agent through questioning**.
- The idea came from a friend's suggestion: "Build a virtual brain from the information in my head, compare it with a brain built from subject A, and clearly see what I know and what I don't."

## 3. Project goals

1. **Product goal**: Let learners see at a glance where their knowledge stands relative to a target (what they know, what they don't, and what they wrongly think they know), and what to study first.
2. **Portfolio goal**: A flagship project for AI/ML engineering applications. It should demonstrate:
   - A design grounded in established research (KST, BKT)
   - LLM agent design skills, with a clear boundary between deterministic code and LLM judgment
   - **Quantitative evaluation** skills, measuring system performance with simulated learners
3. **First domain**: Traditional Machine Learning (linear regression, logistic regression, decision trees, naive Bayes, etc.)

## 4. Core concept model

### 4.1 One sky, one brain, many constellations

| Concept | Description | Visual metaphor |
|---|---|---|
| **Universe (global concept graph)** | All concept nodes and prerequisite edges | The whole night sky |
| **My brain (Learner Brain)** | **Exactly one per user.** Holds mastery and status for every concept in the universe | Star size, brightness, twinkle |
| **Target constellation (Target)** | A course or a JD. A subset of concepts plus per-concept importance | Constellation lines connecting stars |

- Do not create a new learner brain per target. The only exception is when the user explicitly asks for a new brain.
- Learning is shared. A star that gets brighter while studying for JD A also appears bright in JD B's constellation if JD B requires the same concept.
- Adding a target does not make the brain grow. A target decides **what to grow**. Stars get brighter only through **diagnosis and learning**.
- When a target introduces a new concept, a new star is added to the universe and the agent runs a diagnosis to fill in its brightness.

### 4.2 Research foundations

- **KST (Knowledge Space Theory)**: Represents the knowledge structure through prerequisite relationships between concepts.
  - Use prerequisite inference to reduce the number of questions (e.g., if the learner doesn't know entropy, they likely don't know information gain either).
  - **Outer fringe**: Concepts whose prerequisites are all mastered but which are not yet mastered themselves. Used to recommend what to learn next.
- **BKT (Bayesian Knowledge Tracing)**: Tracks the probability that the learner knows each concept and performs a Bayesian update after every answer.
- Tagline for describing the project: **"KST-based knowledge structure + BKT-style mastery tracing + LLM agent"**

## 5. Functional requirements

### 5.1 Included in the MVP

#### F1. Domain graph (course constellation)
- **Manually curate** 30 to 50 Traditional ML concepts and their prerequisites (draft in Appendix A).
- Do not use LLM auto-extraction at first. A reliable ground-truth graph is required for evaluation.
- Each concept has an ID, name, short definition, cluster (foundations, core ML, linear models, trees, probabilistic models, etc.), and a list of prerequisites.

#### F2. Diagnostic agent (adaptive diagnostic interview)
- Optionally start with a **brain dump** ("Tell me freely what you know about this subject"). The LLM maps the content to concept nodes and uses it as an initial prior.
- Then loop:
  1. Select the next concept to diagnose (most uncertain, considering prerequisites)
  2. Decide the question type (definition, application, misconception probe)
  3. Generate the question
  4. **Ask for confidence first** (F3)
  5. Wait for the user's answer
  6. Grade (verdict + misconception tags + rationale)
  7. BKT update + KST propagation
  8. Decide whether to ask a follow-up (for partially correct or ambiguous answers)
  9. Decide whether to stop (uncertainty for all target concepts below threshold, or question limit reached)
- A diagnosis must be pausable and resumable later.

#### F3. Metacognitive diagnosis (confidence vs. correctness) ⭐ key differentiator
- Before answering, ask "How confident are you?" (e.g., a 1 to 4 scale, or low/medium/high).
- Classify each concept into four categories based on confidence and correctness.

| | Correct | Incorrect |
|---|---|---|
| **Confident** | Truly known star | **Illusion star** (most important) |
| **Not confident** | Hidden star | Unknown star |

- "Illusion stars" must be clearly distinguishable visually. This feature directly addresses the original idea of "not knowing what you don't know."

#### F4. Constellation view and constellation toggle
- The sky (all concepts) stays fixed. The user toggles which target constellation to display.
  - e.g., "Show course constellation / Show JD A constellation"
- Star size and brightness scale with mastery. See Section 7 for detailed rules.
- Clicking a star shows concept info, my mastery, diagnosis history, and learning materials.

#### F5. Learning path
- Sort gap concepts for the selected target by prerequisite order (topological sort, outer fringe first).
- Link each concept to textbook sources via RAG.
- Allow re-diagnosis to update mastery.

#### F6. Simulated learner evaluation ⭐ key differentiator
- Give an LLM a persona with a **hidden knowledge mask** ("a student who knows only these concepts and holds these misconceptions"), and measure how accurately the diagnostic agent recovers that mask.
- Simulated learners should support noise (guess, slip), misconceptions, and overconfident or underconfident tendencies.
- Metrics:
  - Gap detection precision / recall / F1
  - Illusion-star detection accuracy (evaluates F3)
  - Number of questions to convergence (question efficiency)
  - Calibration of mastery estimates (e.g., Brier score)
- Baselines: random concept order, fixed concept order, BKT without KST propagation
- Results must be produced by reproducible scripts and a report (tables, charts).

### 5.2 Added in phase 2

#### F7. JD constellation
- When a JD is pasted, the LLM extracts required concepts and maps them to concepts in the universe.
  - Existing star: link it. Missing concept: propose a new star candidate.
  - Prerequisites for new stars are proposed by the LLM and **confirmed by the user** before being added.
- JDs often use phrases broader than a concept or focused on tools, such as "ML fundamentals" or "experience with scikit-learn".
  - Map broad phrases to concept groups (clusters).
  - Store tool/experience requirements separately from concept stars (shown differently in the constellation or as a separate list).
- Features:
  - Show "stars remaining to reach this position"
  - Generate likely interview questions focused on gap concepts
  - Overlay multiple JDs to highlight "frequently required stars where I'm weak"
  - Compare JDs ("which position am I closest to?")

### 5.3 Future ideas (not implemented now)
- Misconception propagation: warn on stars that depend on a star with a misconception
- Explain unknown stars through known stars: generate explanations anchored in already-bright stars
- Forgetting curve: stars gradually fade without review
- Shooting-star animation (see Section 7)
- LLM auto-extraction of the domain graph (concepts and prerequisites from textbook PDFs)
- Additional subjects

## 6. Agent design principle: deterministic vs. LLM judgment

This is a key talking point for interviews, so keep the boundary clear in the code structure as well.

| Deterministic code (algorithms) | LLM judgment |
|---|---|
| Selecting candidate concepts to diagnose (BKT uncertainty + KST prerequisites) | Choosing the question type (definition / application / misconception probe) |
| BKT update, KST propagation | Generating questions |
| Stopping criteria (probability threshold, question limit) | Grading free-text answers, tagging misconceptions |
| Ordering the learning path (topological sort, outer fringe) | Deciding whether and how to ask a follow-up on ambiguous answers |
| Metacognitive four-way classification | Mapping brain-dump content to concept nodes |
| | Extracting and mapping concepts from JDs (phase 2) |

- All LLM outputs are **structured with Pydantic schemas** (e.g., grading result `{verdict, misconception_tags, rationale}`).
- Grading uses a per-concept rubric.

## 7. UI/UX requirements

### 7.1 Theme
- A theme built around **stars in space and the mystery of the universe**.
- In short, it should feel like **Obsidian's graph view, reimagined as constellations**.
- Like Stellarium, "my brain's constellation" and "the target knowledge constellation" are each visible. (Stellarium is a reference point, not exactly the desired look.)
- Dark night-sky background, subtle background stars, soft glow.

### 7.2 Star rendering rules
| State | Rendering |
|---|---|
| Concept I clearly know | Large, bright, twinkling star |
| Concept I barely know | Small, dim, faintly twinkling star |
| Illusion star (confident but wrong) | Clearly distinct, e.g., different color or flicker |
| Not yet diagnosed | Faint outline only |
| Part of the selected target constellation | Connected by constellation lines |

- Map mastery probability (0 to 1) continuously to size, brightness, and twinkle speed.
- Use a force-directed layout for star positions. Concepts in the same cluster (linear models, tree-based, probabilistic models, etc.) should naturally gather like a constellation.

### 7.3 Animation (future)
- When knowledge expands, **a star travels like a shooting star and a new star appears in a new position**.
- With a force-directed layout, this blends naturally with the motion of new nodes settling into place.

### 7.4 Main screens
1. **Constellation view (main)**: sky + constellation toggle + legend
2. **Diagnostic chat**: agent questions, confidence input, answer input, feedback
3. **Star detail panel**: concept definition, mastery, diagnosis history, learning materials
4. **Learning path**: ordered list of concepts to study next
5. **JD input / comparison screen** (phase 2)

## 8. Tech stack

| Area | Choice | Notes |
|---|---|---|
| Frontend | React + TypeScript (Vite) | Canvas/WebGL recommended for the star map (e.g., choose among D3 force + Canvas, react-force-graph, PixiJS) |
| Backend | FastAPI (Python) | Agent and BKT are both Python, so no Spring Boot |
| Agent | LangGraph | State machine, conditional branching, interrupt to wait for user answers, checkpointer for resuming sessions |
| LLM output | Pydantic schemas | Structured output |
| LLM | LLM API (generation, grading, embeddings) | Provider swappable via config |
| DB | PostgreSQL | Concepts/edges, targets, mastery, items, response logs. Neo4j not needed at this scale |
| Vector DB | Chroma | Textbook chunks (ISLR, scikit-learn docs, etc.) |
| Observability | Langfuse or LangSmith | Trace agent decisions |
| Runtime | Docker Compose | Run all services with one command |
| Evaluation | Python scripts + report | Simulated learner experiments |

## 9. Data model (draft)

```
concepts            (id, name, definition, cluster, source_refs)
concept_edges       (prereq_id, concept_id)                      -- prereq -> concept
targets             (id, type[course|jd], title, raw_text, created_at)
target_concepts     (target_id, concept_id, importance_weight)
target_requirements (target_id, text, kind[tool|experience|other]) -- non-concept JD requirements (phase 2)
users               (id, name)
learner_mastery     (user_id, concept_id, p_known, status, last_updated)
                    -- status: unknown | known | misconception (illusion) | hidden | not_assessed
bkt_params          (concept_id, p_init, p_learn, p_guess, p_slip)
items               (id, concept_id, type[definition|application|misconception], difficulty, prompt, rubric, generated)
sessions            (id, user_id, target_id, state, created_at)  -- linked to LangGraph checkpoints
responses           (id, session_id, item_id, answer, confidence, verdict, misconception_tags, rationale, created_at)
```

## 10. BKT / KST implementation notes

- BKT parameters: `p_init`, `p_learn`, `p_guess`, `p_slip` (per concept, start with defaults)
- On a correct observation:
  `P(L|correct) = P(L)(1 - slip) / [P(L)(1 - slip) + (1 - P(L)) guess]`
- On an incorrect observation:
  `P(L|wrong) = P(L) slip / [P(L) slip + (1 - P(L))(1 - guess)]`
- Learning transition afterward: `P(L) = P(L|obs) + (1 - P(L|obs)) * p_learn` (keep p_learn small or 0 during diagnosis)
- Define a rule for partially correct answers (e.g., treat as a 0.5 observation).
- KST propagation: if a prerequisite's mastery is very low, lower the prior of dependent concepts. If a dependent concept is clearly known, raise the prior of its prerequisites. Propagation strength is configurable.
- Implement it from scratch (a few dozen lines). Use pyBKT as a reference if needed.

## 11. Development phases (milestones)

| Phase | Scope | Done when |
|---|---|---|
| **Phase 0** | Repo structure, Docker Compose, FastAPI/React skeleton, DB connection | Everything runs with `docker compose up` |
| **Phase 1** | Curate domain graph JSON + DB seed + **constellation view** (with mock mastery data) | Star size/brightness mapping and constellation toggle work on screen |
| **Phase 2** | BKT/KST engine + unit tests | Scenario tests pass |
| **Phase 3** | LangGraph diagnostic agent + grading + confidence (metacognition) + diagnostic chat UI | Running a full diagnosis updates the constellation |
| **Phase 4** | **Simulated learner evaluation** pipeline + baseline comparison report | Metric tables and charts are generated reproducibly |
| **Phase 5** | Learning path + Chroma RAG source linking | Each gap concept shows recommended order and sources |
| **Phase 6** | **JD constellation** (F7) | JD input → constellation created → toggle/comparison works |
| **Phase 7** | Shooting-star animation and other future features | |

- MVP = Phases 0 to 5 (course constellation + metacognitive diagnosis + evaluation)
- At the end of each phase, update the README with progress and screenshots.

## 12. Portfolio / interview talking points

- **Problem**: "You don't know what you don't know," a fundamental problem in learning
- **Approach**: KST-based knowledge structure + BKT mastery tracing + LLM agent diagnosis
- **Differentiators**:
  1. Goes beyond a single mastery score by comparing **confidence vs. correctness** to surface illusions of knowledge (metacognition)
  2. Extends targets from courses to **job postings** (born from a problem I face myself)
  3. **Quantitative evaluation with simulated learners** (gap detection recall, question efficiency, improvement over baselines)
- **Design story**: How I split responsibilities between deterministic algorithms and LLM judgment (Section 6)
- Reference keywords: Knowledge Space Theory, Bayesian Knowledge Tracing, Knowledge Tracing (BKT, DKT), metacognition / confidence calibration

---

## Appendix A. Traditional ML domain graph draft

> Format: `concept` ← prerequisites. To be revised during curation.

**Foundations**
- `probability_basics`
- `conditional_probability` ← probability_basics
- `bayes_theorem` ← conditional_probability
- `conditional_independence` ← conditional_probability
- `expectation_variance` ← probability_basics
- `vectors_matrices`
- `derivatives_gradients`
- `loss_function`
- `gradient_descent` ← derivatives_gradients, loss_function
- `mse` ← loss_function
- `log_loss_cross_entropy` ← loss_function, probability_basics
- `entropy` ← probability_basics
- `gini_impurity` ← probability_basics

**Core ML**
- `supervised_learning`
- `train_val_test_split` ← supervised_learning
- `overfitting_underfitting` ← train_val_test_split
- `bias_variance_tradeoff` ← overfitting_underfitting, expectation_variance
- `regularization_l1_l2` ← overfitting_underfitting, loss_function
- `cross_validation` ← train_val_test_split
- `feature_scaling` ← vectors_matrices
- `confusion_matrix` ← supervised_learning
- `classification_metrics` (accuracy, precision, recall, F1) ← confusion_matrix
- `roc_auc` ← classification_metrics
- `regression_metrics` (MSE, MAE, R²) ← mse

**Linear Regression**
- `linear_regression` ← supervised_learning, mse, vectors_matrices
- `ols_normal_equation` ← linear_regression, vectors_matrices
- `linear_regression_gd` ← linear_regression, gradient_descent
- `linear_regression_assumptions` ← linear_regression
- `ridge_lasso` ← linear_regression, regularization_l1_l2

**Logistic Regression**
- `sigmoid`
- `odds_log_odds` ← probability_basics
- `logistic_regression` ← linear_regression, sigmoid, log_loss_cross_entropy
- `logistic_regression_training` ← logistic_regression, gradient_descent
- `decision_boundary` ← logistic_regression
- `logistic_coefficient_interpretation` ← logistic_regression, odds_log_odds
- `softmax_multiclass` ← logistic_regression

**Decision Tree**
- `information_gain` ← entropy
- `decision_tree` ← supervised_learning, information_gain, gini_impurity
- `tree_pruning_depth` ← decision_tree, overfitting_underfitting
- `regression_tree` ← decision_tree, mse

**Naive Bayes**
- `naive_bayes` ← bayes_theorem, conditional_independence, supervised_learning
- `laplace_smoothing` ← naive_bayes
- `nb_variants` (Gaussian, Multinomial, Bernoulli) ← naive_bayes

**Extension candidates (later)**
- `knn`, `distance_metrics`, `svm`, `random_forest`, `ensemble_bagging_boosting`

## Appendix B. Learning material candidates (for RAG)
- ISLR (An Introduction to Statistical Learning), free PDF
- scikit-learn official documentation (User Guide)
