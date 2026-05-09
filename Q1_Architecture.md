# Q1. Architecture Design - AI Lead Qualification + Smart Response System

## Goal
Build a production-aware system that accepts lead input from a website form or chat widget, classifies the lead as `Hot`, `Warm`, or `Cold`, generates a personalised response, stores the result, and handles failures safely.

## High-Level Architecture

```text
[Form / Chat UI]
        |
        v
[API Gateway / Backend Endpoint]
        |
        v
[Input Validation + Normalization]
        |
        +----------------------------+
        |                            |
        v                            v
[Sync Rules Engine]          [Queue / Job Broker]
        |                            |
        |                            v
        |                   [Lead Processing Worker]
        |                            |
        |                            +-----------------------------+
        |                            |                             |
        v                            v                             v
[Fast Reject / Needs Info]   [Lead Classification]         [Response Generation]
        |                            |                             |
        +----------------------------+-------------+---------------+
                                                  |
                                                  v
                                      [DB + CRM + Audit Logs]
                                                  |
                                                  v
                                      [Email / Chat Reply Sender]
                                                  |
                                                  v
                                          [Monitoring + Alerts]
```

## 1. Input Layer

### Sources
- Website lead form
- Chat widget
- Optional future sources: WhatsApp, Facebook ads, inbound email parsing

### API Layer
- `POST /api/leads`
- Accepts structured JSON:
  - `name`
  - `email`
  - `phone`
  - `company`
  - `source`
  - `message`
  - `campaign`
  - `timestamp`

### Input Validation
- Validate required fields
- Normalize whitespace, casing, and phone/email formats
- Run spam/garbage checks before any LLM call
- Generate a `lead_id` and `request_id` for traceability

## 2. Classification Logic

Use a **hybrid approach** instead of pure prompt-only logic.

### Layer A: Deterministic Rules
Fast, cheap, reliable checks:
- Missing message or invalid contact info -> `Needs Review` or `Cold`
- Spam phrases / bot patterns -> `Cold`
- Strong buying intent keywords:
  - "book a call"
  - "budget approved"
  - "need this week"
  - "demo asap"
- High-value metadata:
  - company size
  - service interest
  - budget range
  - timeline urgency

### Layer B: LLM Classification
If input is valid, pass normalized lead context to the model to return:
- `label`: `Hot`, `Warm`, or `Cold`
- `confidence`: `0-1`
- `reason`: short grounded explanation
- `missing_info`: list of fields that would improve certainty

### Final Decision
- Combine rules score + LLM result
- If confidence is low, mark:
  - `Warm` with follow-up question, or
  - `Needs Review` for human triage

## 3. LLM / Model Usage

### Model 1: Lead Qualification
Purpose:
- Understand intent
- Infer urgency
- Detect commercial seriousness
- Produce structured JSON only

### Model 2: Smart Response Generation
Purpose:
- Generate a concise, personalised reply
- Mention the lead's context
- Match the lead temperature
- Suggest next best action

### Guardrails
- Use structured prompts
- Use JSON schema / response format enforcement
- Never let the model invent product features, pricing, or guarantees
- Inject only approved company context from internal configuration

## 4. Response Generation

The response module uses:
- lead profile
- classification label
- confidence
- known business offerings
- approved CTA templates

### Response Strategy by Class
- `Hot`: direct CTA, schedule call/demo, fast response tone
- `Warm`: helpful reply, clarify need, propose next step
- `Cold`: polite acknowledgement, lightweight nurture, low-pressure CTA

### Output Format
- `subject`
- `message`
- `channel`: email/chat
- `tone`
- `cta`

## 5. Storage Layer

### Primary DB
Recommended:
- PostgreSQL for transactional storage

### Tables
- `leads`
- `lead_events`
- `classifications`
- `responses`
- `delivery_status`
- `model_logs`

### CRM Sync
Push qualified leads to CRM such as HubSpot or Salesforce with:
- lead status
- summary
- classification
- assigned owner
- last response sent

## 6. Queue / Async Handling

Use async processing so the frontend stays fast.

### Flow
1. API receives lead
2. Stores raw payload
3. Pushes job to queue
4. Worker processes classification + response generation
5. Result stored and delivered asynchronously

### Recommended Tools
- Redis + Celery / RQ for simple implementation
- SQS / RabbitMQ / Kafka for larger scale

### Why Async
- Prevents request timeouts
- Supports retries
- Handles traffic spikes
- Separates ingestion from model latency

## 7. Fallbacks

### If LLM Fails
- Retry with exponential backoff
- Use backup model or smaller fallback model
- Fall back to rule-based classification
- Send safe template response:
  - "Thanks for reaching out. Our team will review your request and get back to you shortly."

### If Classification Is Uncertain
- Mark as `Warm` or `Needs Review`
- Ask one clarifying question instead of overcommitting

### If CRM Is Down
- Store sync event in retry queue
- Preserve lead locally first

## 8. Production Considerations

### Scalability
- Stateless API layer
- Horizontal worker scaling
- Queue-based backpressure
- Cached prompt templates and business context

### Security
- Encrypt PII at rest
- Mask sensitive logs
- Apply rate limiting
- Use role-based admin access

### Reliability
- Idempotent job processing
- Correlation IDs
- Dead-letter queue for failed jobs
- Audit trail for model decisions

## 9. Recommended Practical Stack

- Frontend: React or simple website form/chat widget
- API: FastAPI
- Queue: Redis + Celery
- DB: PostgreSQL
- CRM: HubSpot / Salesforce integration
- LLM: production API with JSON output support
- Monitoring: Prometheus + Grafana + Sentry

## 10. Summary

This design stays simple but production-aware:
- synchronous validation
- asynchronous AI processing
- hybrid rules + LLM classification
- grounded personalised responses
- storage, retries, audit logs, and fallback paths

That makes it practical for an MVP while still being scalable enough for real-world use.
