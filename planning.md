# Provenance Guard Planning

## Detection Signals

### Signal 1 – Groq LLM
- Measures semantic patterns that suggest AI-generated writing.
- Returns a score between 0 and 1.
- Strength: understands writing style and coherence.
- Weakness: may misclassify highly polished human writing.

### Signal 2 – Stylometric Heuristics
Measures structural writing characteristics:
- Sentence length variance
- Vocabulary diversity (type-token ratio)
- Punctuation density

Returns a score between 0 and 1.

Strength:
- Fast
- Explainable
- Independent from the LLM

Weakness:
- Poems and short texts may produce unreliable scores.

## Confidence Representation

Final confidence is the average of the Groq score and the stylometric score.

0.80–1.00 → High-confidence AI

0.40–0.79 → Uncertain

0.00–0.39 → High-confidence Human

## Transparency Labels

High-confidence AI:
"This content is likely AI-generated with high confidence."

Uncertain:
"The system cannot confidently determine whether this content is AI-generated or human-written."

High-confidence Human:
"This content appears to be human-written with high confidence."

## Appeals Workflow

Creators submit:
- content_id
- creator_reasoning

The system:
- Updates status to under_review
- Stores the appeal in the audit log
- Preserves the original decision

## Edge Cases

- Poetry
- Very short text
- Formal academic writing
- Non-native English writing

## Architecture

Submission Flow

POST /submit
↓
Groq Signal
↓
Stylometric Signal
↓
Confidence Score
↓
Transparency Label
↓
Audit Log
↓
Response

Appeal Flow

POST /appeal
↓
Update Status
↓
Audit Log
↓
Response

## AI Tool Plan

Milestone 3:
Generate Flask endpoints and Groq integration.

Milestone 4:
Generate stylometric scoring and confidence calculation.

Milestone 5:
Generate transparency labels, appeal endpoint, rate limiting and audit logging.