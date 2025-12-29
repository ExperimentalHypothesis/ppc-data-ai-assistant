Perfect. This mindset is exactly what clients pay for.
What you’re describing is the difference between “a demo that works” and “an engineering system that improves over time.”

I’ll structure this into (A) a concrete RAG improvement plan and (B) an evaluation strategy you can start implementing immediately, both fully compatible with your event-sourced design.

⸻

A. A Practical Plan for RAG Tuning (Step by Step)

You should think of RAG quality as something you measure, log, and iteratively improve, not something you “get right” upfront.

⸻

1. Fix the Root Cause of Your Bad Retrieval (Why It Failed)

Your retrieved chunks were technically correct, but semantically wrong.

Why?

What the user asked

“odstranění platební karty”

What RAG returned
	•	Missing bank
	•	Payment in process
	•	Missing invoices
	•	ADK limit

Why this happened

Your embedding search likely:
	•	uses the raw user query
	•	without:
	•	normalization
	•	intent expansion
	•	metadata filtering

So the vector DB matched:
	•	payment-related content
	•	but not the correct procedure

👉 This is not a vector DB problem.
👉 This is a query formulation + ranking problem.

⸻

2. Introduce a Query Normalization Step (Critical)

Never embed raw user messages directly.

Instead:

New agent (lightweight, cheap LLM)

SearchQueryGeneratorAgent

Input:

"Moc prosím o odstranění platební karty: info@boardparadise.sk..."

Output schema:

class RagSearchQueryLLM(BaseModel):
    canonical_query: str
    keywords: list[str]
    service: Literal["payment", "offers", "billing"]
    intent: Literal["removal", "investigation", "refund", "configuration"]

Example output:

{
  "canonical_query": "Removal or forgetting of payment card for autopay",
  "keywords": ["autopay", "payment card", "token", "removal"],
  "service": "payment",
  "intent": "removal"
}

This alone will improve retrieval dramatically.

⸻

3. Metadata-First Filtering (You Already Have This!)

Your documents have:

"Header 1": "Removal/forgetting of payment card for autopay"
"service": "Legacy Payment"

So do two-stage retrieval:

Stage 1 – Metadata filter

WHERE service = 'Legacy Payment'
AND header ILIKE '%payment%'

Stage 2 – Vector similarity inside the filtered set

This avoids retrieving:
	•	invoices
	•	banks
	•	limits

⸻

4. Add Chunk Ranking Signals (Beyond Cosine Similarity)

After retrieval, rank by:

Signal	Example
Header match	“payment card” in header
Keyword overlap	autopay, token
Recency	version number
Section type	procedure > FAQ

Store this as:

RagChunkScore(
    similarity=0.83,
    header_match=True,
    keyword_overlap=4
)

This is gold for debugging and evals.

⸻

5. Log Retrieval as First-Class Events (You’re Already Halfway There)

Add:

RagChunksEvaluatedEvent(
    query="Removal of payment card",
    candidates=[...],
    selected=[...]
)

This enables:
	•	offline analysis
	•	training data
	•	client transparency

⸻

B. Evaluation: The Missing Superpower

Clients love this part when you show it.

⸻

1. Define What “Good” Means (Explicitly)

For your payment oncall assistant, “good” means:
	1.	Correct procedure
	2.	Correct system (PayU, DB, FO)
	3.	Correct ordering of steps
	4.	Safe instructions (no destructive steps)
	5.	Clear user communication

Now you can measure.

⸻

2. Create a Golden Dataset (Start Small)

Start with 20–30 real historical Slack cases.

For each case, store:

class PaymentCaseEval(BaseModel):
    user_request: str
    expected_section: str
    expected_steps: list[str]

Example:

{
  "user_request": "odstranění platební karty",
  "expected_section": "Removal/forgetting of payment card for autopay",
  "expected_steps": [
    "Check payments_recurrent status",
    "Update status to token_deleted"
  ]
}

This is your north star.

⸻

3. Automated RAG Eval (No LLM Needed at First)

For each run:

Retrieval Metrics
	•	Did we retrieve the expected section?
	•	Was it in top-1? top-3?
	•	Similarity score?

Plan Metrics
	•	Are all expected steps present?
	•	Are there hallucinated steps?

You can do this deterministically at first.

⸻

4. LLM-as-a-Judge (Later, Optional)

Later, add:

SYSTEM: You are evaluating an AI oncall assistant.
Compare expected vs generated plan.
Score correctness 0–5.

But do this after deterministic checks.

⸻

5. Where This Fits in Your Architecture (Cleanly)

This is the beauty of your design:
	•	All inputs are events
	•	All outputs are events
	•	State is replayable

So you can:
	•	replay old runs
	•	re-run them with improved RAG
	•	compare outcomes

👉 That’s exactly what “learning system” means in practice.

⸻

C. Why This Is Client-Grade Architecture

When you present this to clients, you’re not selling:

“We use GPT-4 and embeddings”

You’re selling:
	•	continuous improvement
	•	traceability
	•	auditability
	•	evaluation-driven tuning

That’s enterprise-grade AI engineering.

⸻

If you want next steps, I suggest:
	1.	Define RagSearchQueryLLM schema
	2.	Implement metadata-first retrieval
	3.	Create your first 10 eval cases
	4.	Add RagRetrievalEvaluatedEvent

You’re building this exactly the right way.