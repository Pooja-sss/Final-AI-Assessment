# Q2. Implemented Core Part - Lead Classification Module

I chose to implement the **Lead Classification** core because it is the decision engine that drives downstream response generation, CRM routing, and sales prioritisation.

## What This Module Does

The implementation follows a **hybrid design**:
- validates and normalizes lead input
- rejects obvious spam / garbage early
- computes a lightweight rules-based score
- optionally calls an LLM for semantic classification
- combines both into a final label: `Hot`, `Warm`, or `Cold`
- returns a structured result with confidence and reason

## Why I Chose This Part

This is the highest-leverage module because:
- bad classification hurts business outcomes
- response generation depends on it
- it is easy to test in isolation
- it shows production thinking: rules, confidence, fallback, and traceability

## Implementation Highlights

- Deterministic rules reduce cost and latency
- LLM is used only for nuance, not as the only source of truth
- Invalid or weak inputs are handled before the model call
- The module supports fallback when the model fails
- Output is structured and easy to persist in DB / CRM

## Code

The working reference implementation is in [lead_classification.py](/abs/path/c:/Users/rahul/OneDrive/Pictures/Documents/7th%20semster/New%20folder/lead_classification.py:1).

### Core Logic Summary

1. Normalize lead data
2. Validate minimum usable fields
3. Detect spam / garbage
4. Calculate rule-based score from urgency, budget, buying intent, and enterprise signals
5. If enabled, call LLM for semantic judgment
6. Merge rules + LLM into final classification
7. Return JSON-ready result

## Example Input

```json
{
  "name": "Aman Gupta",
  "email": "aman@acme.com",
  "company": "Acme Health",
  "source": "website_form",
  "message": "We need an AI video automation solution for our campaign launch this month. Budget is approved and we want to schedule a demo this week."
}
```

## Example Output

```json
{
  "label": "Hot",
  "confidence": 0.9,
  "reason": "High urgency and strong commercial intent detected from both rule signals and message content.",
  "rule_score": 8,
  "llm_used": false,
  "needs_human_review": false,
  "missing_info": []
}
```

## Production Notes

- In production, the `call_llm_classifier()` method would call a real LLM endpoint with JSON schema enforcement
- The worker should store the full result in a `classifications` table
- Low-confidence results should be routed to human review
- Model failures should fall back to deterministic rules instead of failing the full pipeline

## Why This Is Practical

This implementation is intentionally simple, readable, and extensible. It avoids overengineering while still covering the real issues a production lead-qualification system faces: noisy input, latency, model dependence, fallback behavior, and explainability.
