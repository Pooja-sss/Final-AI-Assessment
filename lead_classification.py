from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Any


HOT_KEYWORDS = {
    "demo",
    "schedule a call",
    "book a call",
    "asap",
    "this week",
    "urgent",
    "budget approved",
    "proposal",
    "pricing",
    "ready to start",
}

WARM_KEYWORDS = {
    "interested",
    "learn more",
    "explore",
    "curious",
    "looking for",
    "need help",
    "can someone contact me",
}

SPAM_KEYWORDS = {
    "crypto",
    "casino",
    "forex",
    "betting",
    "seo package",
    "backlinks",
    "earn money fast",
}


@dataclass
class LeadInput:
    name: str = ""
    email: str = ""
    phone: str = ""
    company: str = ""
    source: str = ""
    message: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ClassificationResult:
    label: str
    confidence: float
    reason: str
    rule_score: int
    llm_used: bool
    needs_human_review: bool
    missing_info: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "label": self.label,
            "confidence": self.confidence,
            "reason": self.reason,
            "rule_score": self.rule_score,
            "llm_used": self.llm_used,
            "needs_human_review": self.needs_human_review,
            "missing_info": self.missing_info,
        }


class LeadClassifier:
    """Hybrid lead classifier using rules first, with a placeholder LLM hook."""

    def classify(self, lead: LeadInput, use_llm: bool = False) -> ClassificationResult:
        normalized = self._normalize(lead)
        validation = self._validate(normalized)
        if validation is not None:
            return validation

        if self._is_spam(normalized.message):
            return ClassificationResult(
                label="Cold",
                confidence=0.98,
                reason="Spam or irrelevant commercial content detected.",
                rule_score=-5,
                llm_used=False,
                needs_human_review=False,
                missing_info=[],
            )

        rule_score = self._score_rules(normalized)
        missing_info = self._missing_info(normalized)

        if use_llm:
            llm_result = self.call_llm_classifier(normalized)
            return self._merge_results(rule_score, missing_info, llm_result)

        label, confidence = self._label_from_score(rule_score)
        return ClassificationResult(
            label=label,
            confidence=confidence,
            reason=self._reason_from_score(rule_score, missing_info),
            rule_score=rule_score,
            llm_used=False,
            needs_human_review=confidence < 0.65,
            missing_info=missing_info,
        )

    def _normalize(self, lead: LeadInput) -> LeadInput:
        def clean(value: str) -> str:
            return re.sub(r"\s+", " ", value or "").strip()

        return LeadInput(
            name=clean(lead.name),
            email=clean(lead.email).lower(),
            phone=clean(lead.phone),
            company=clean(lead.company),
            source=clean(lead.source).lower(),
            message=clean(lead.message),
            metadata=lead.metadata or {},
        )

    def _validate(self, lead: LeadInput) -> ClassificationResult | None:
        if not lead.message:
            return ClassificationResult(
                label="Cold",
                confidence=0.9,
                reason="Lead message is empty, so intent cannot be evaluated.",
                rule_score=-3,
                llm_used=False,
                needs_human_review=False,
                missing_info=["message"],
            )

        if len(lead.message) < 4:
            return ClassificationResult(
                label="Cold",
                confidence=0.86,
                reason="Lead input is too short to indicate meaningful interest.",
                rule_score=-2,
                llm_used=False,
                needs_human_review=False,
                missing_info=["message", "use_case", "timeline"],
            )

        if lead.email and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", lead.email):
            return ClassificationResult(
                label="Warm",
                confidence=0.55,
                reason="Interest may exist, but the email format is invalid.",
                rule_score=0,
                llm_used=False,
                needs_human_review=True,
                missing_info=["valid_email"],
            )

        return None

    def _is_spam(self, message: str) -> bool:
        lowered = message.lower()
        if any(keyword in lowered for keyword in SPAM_KEYWORDS):
            return True
        if "http://" in lowered or "https://" in lowered:
            if len(lowered.split()) < 8:
                return True
        return False

    def _score_rules(self, lead: LeadInput) -> int:
        score = 0
        message = lead.message.lower()

        for keyword in HOT_KEYWORDS:
            if keyword in message:
                score += 2

        for keyword in WARM_KEYWORDS:
            if keyword in message:
                score += 1

        if lead.company:
            score += 1
        if lead.email and not lead.email.endswith(("@gmail.com", "@yahoo.com", "@hotmail.com")):
            score += 1
        if any(token in message for token in ("budget", "timeline", "launch", "team", "campaign")):
            score += 1
        if any(token in message for token in ("this month", "immediately", "next week")):
            score += 2

        return score

    def _missing_info(self, lead: LeadInput) -> list[str]:
        missing = []
        message = lead.message.lower()

        if not lead.company:
            missing.append("company")
        if "budget" not in message:
            missing.append("budget")
        if not any(token in message for token in ("week", "month", "asap", "urgent", "timeline")):
            missing.append("timeline")
        if not any(token in message for token in ("use case", "campaign", "automation", "solution", "goal")):
            missing.append("use_case")

        return missing

    def _label_from_score(self, score: int) -> tuple[str, float]:
        if score >= 6:
            return "Hot", 0.9
        if score >= 3:
            return "Warm", 0.74
        return "Cold", 0.82

    def _reason_from_score(self, score: int, missing_info: list[str]) -> str:
        if score >= 6:
            return "Strong buying signals, urgency, or commercial readiness detected."
        if score >= 3:
            if missing_info:
                return "Relevant interest is present, but some qualification details are still missing."
            return "Moderate intent detected with reasonable fit."
        return "Weak qualification signals detected from the current lead input."

    def call_llm_classifier(self, lead: LeadInput) -> dict[str, Any]:
        """
        Placeholder for a real LLM call.

        In production, this should:
        - send a structured prompt
        - enforce JSON schema output
        - include retries and timeout handling
        """
        raise NotImplementedError("Connect this method to a real LLM provider.")

    def _merge_results(
        self,
        rule_score: int,
        missing_info: list[str],
        llm_result: dict[str, Any],
    ) -> ClassificationResult:
        llm_label = llm_result.get("label", "Warm")
        llm_confidence = float(llm_result.get("confidence", 0.5))
        reason = llm_result.get("reason", "LLM classification completed.")
        final_label = llm_label

        if rule_score >= 6 and llm_label == "Cold":
            final_label = "Warm"
        elif rule_score < 3 and llm_label == "Hot":
            final_label = "Warm"

        final_confidence = min(0.98, max(0.5, (llm_confidence + self._label_from_score(rule_score)[1]) / 2))

        return ClassificationResult(
            label=final_label,
            confidence=round(final_confidence, 2),
            reason=reason,
            rule_score=rule_score,
            llm_used=True,
            needs_human_review=final_confidence < 0.65,
            missing_info=missing_info or llm_result.get("missing_info", []),
        )


if __name__ == "__main__":
    classifier = LeadClassifier()
    sample_lead = LeadInput(
        name="Aman Gupta",
        email="aman@acme.com",
        company="Acme Health",
        source="website_form",
        message=(
            "We need an AI video automation solution for our campaign launch this month. "
            "Budget is approved and we want to schedule a demo this week."
        ),
    )
    print(classifier.classify(sample_lead).to_dict())
