# Q4. Edge Cases and Failure Handling

## 1. Low / Garbage Input

Examples:
- "hi"
- random symbols
- empty message
- fake email
- spam links

### Handling
- Run validation before LLM call
- Reject clearly invalid submissions
- Mark low-information leads as `Cold` or `Needs More Info`
- Send a safe follow-up such as:
  - "Could you share your use case, timeline, and best contact details?"

### Why
This saves model cost and prevents low-quality automated decisions.

## 2. Ambiguous Leads

Examples:
- "Interested in learning more"
- "Need help with AI"
- "Can someone contact me?"

### Handling
- Use hybrid scoring
- If intent exists but detail is weak, classify as `Warm`
- Ask one targeted clarifying question:
  - use case
  - budget
  - timeline
  - team size

### Why
Ambiguous leads should not be overqualified as `Hot` or discarded as `Cold`.

## 3. Model Failure

Examples:
- provider outage
- malformed model output
- JSON parse error

### Handling
- Retry with exponential backoff
- Use schema validation for model output
- Fall back to rules-based classification
- Send a safe response template if generation fails
- Log the failure event with request ID

### Why
The system should degrade gracefully, not stop working.

## 4. Timeout / API Failure

### Handling
- Run model work asynchronously through a queue
- Set strict timeout per model call
- Retry a limited number of times
- Push exhausted jobs to a dead-letter queue
- Return immediate frontend acknowledgement:
  - "Your request has been received"

### Why
This prevents the user experience from depending directly on model latency.

## 5. Incorrect Classification

No AI classifier will be perfect, so the system should be built for correction.

### Handling
- Store confidence score and reason
- Route low-confidence classifications to human review
- Allow sales team to override label in CRM
- Capture override as feedback data
- Use override logs to improve rules and prompts later

### Example
If the system marks a lead as `Warm` but sales upgrades it to `Hot`, that correction becomes labeled training feedback.

## 6. Duplicate or Repeated Leads

### Handling
- Deduplicate by email, phone, or company + message similarity
- Merge history into one profile
- Avoid sending repeated automated replies

## 7. Unsafe or Sensitive Content

Examples:
- abusive text
- personally sensitive data
- legal or financial requests outside scope

### Handling
- mask sensitive fields in logs
- use moderation or policy checks if needed
- route risky leads to human handling only

## Summary

The system handles edge cases by following one principle:

**When the input or model is uncertain, the system should become safer, simpler, and more human-reviewed.**

That makes it reliable enough for production instead of fragile automation.
