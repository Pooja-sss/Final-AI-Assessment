# Q5. Monitoring Strategy

Monitoring should cover both **system health** and **business quality**.

## 1. System Metrics

### API Metrics
- request count
- request latency
- error rate
- validation failure rate

### Queue Metrics
- queue depth
- job processing time
- retry count
- dead-letter queue count

### Model Metrics
- LLM latency
- timeout rate
- parse failure rate
- fallback rate
- token usage / cost per lead

## 2. Business Metrics

- percentage of `Hot`, `Warm`, `Cold` leads
- lead-to-meeting conversion by class
- response delivery success rate
- average first-response time
- human override rate on classification
- CRM sync success rate

These metrics help verify whether the system is actually helping sales, not just returning outputs.

## 3. Quality Monitoring

- sample model outputs daily or weekly
- review hallucination incidents
- review generic-response rate
- audit low-confidence and overridden cases
- track prompt/version changes against performance

## 4. Logging

For every lead, store:
- `request_id`
- `lead_id`
- input metadata
- rule score
- model output
- final label
- fallback usage
- delivery result

### Important Rule
- log enough for debugging
- do not expose raw sensitive PII in unsecured logs

## 5. Alerting

Create alerts for:
- spike in API failures
- queue backlog crossing threshold
- LLM timeout spike
- CRM sync failure spike
- sudden change in lead distribution, such as 90% of leads becoming `Cold`

## 6. Recommended Tools

- Prometheus / Grafana for metrics dashboards
- Sentry for application errors
- Cloud provider alerts for infra health
- Postgres dashboards for DB performance
- CRM reconciliation job for sync verification

## 7. Success Definition

I would consider the system healthy if:
- most leads are processed successfully without human intervention
- latency stays within SLA
- fallback rate remains low
- sales team trusts the classification enough that override rate is manageable
- lead conversion improves for qualified leads

## Summary

Good monitoring here is not just uptime monitoring. It must answer:
- Is the pipeline healthy?
- Is the model behaving?
- Is sales getting better outcomes because of this system?
