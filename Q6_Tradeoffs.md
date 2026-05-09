# Q6. Design Trade-offs

## 1. Hybrid Rules + LLM vs Pure LLM

### Choice
I chose a hybrid approach.

### Trade-off
- Pure LLM is simpler to prototype
- Hybrid is more reliable, cheaper, and easier to control in production

### Why I Chose Hybrid
Lead qualification has repetitive patterns like urgency, budget, spam, and buying signals. Rules handle these well, while the LLM handles nuance.

## 2. Async Processing vs Fully Synchronous Response

### Choice
I chose queue-based asynchronous processing.

### Trade-off
- Synchronous flow is simpler
- Async adds operational complexity

### Why I Chose Async
Model calls can be slow or fail. Async makes the frontend fast, prevents timeouts, and handles spikes better.

## 3. Simplicity vs Maximum Model Intelligence

### Choice
I prioritized clarity and reliability over a highly complex multi-agent system.

### Trade-off
- A more advanced system could use multiple models, retrieval, and learning loops
- That would increase complexity, cost, and debugging difficulty

### Why
The assessment explicitly asks for a simple, practical, scalable solution. A clean MVP is stronger than overengineering.

## 4. Structured JSON Outputs vs Free-Form Text

### Choice
I enforced structured outputs.

### Trade-off
- Free-form text is faster to prototype
- Structured output is much safer for production integration

### Why
Classification and response modules must feed DB, CRM, and monitoring systems reliably.

## 5. Conservative Fallbacks vs Aggressive Automation

### Choice
I made the fallback behavior conservative.

### Trade-off
- Aggressive automation may respond faster
- Conservative behavior reduces wrong claims and bad qualification decisions

### Why
In lead handling, a safe generic response is better than a confident wrong response.

## 6. Human Review for Low Confidence vs Full Automation

### Choice
I included human review for uncertain cases.

### Trade-off
- Full automation reduces manual effort
- Human review improves trust and correctness

### Why
Sales teams need confidence in the system. Low-confidence cases are exactly where human judgment adds value.

## Final View

The main design philosophy was:

**optimize for practical production reliability, not flashy complexity**

So the system is:
- simple enough to build quickly
- safe enough to run in production
- scalable enough to extend later
