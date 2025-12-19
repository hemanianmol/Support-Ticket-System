from fastapi import FastAPI
from pydantic import BaseModel
from transformers import pipeline

classifier = pipeline(
    task="text-classification",
    model="models1/roberta_category",
    tokenizer="models1/roberta_category",
    return_all_scores=False
)

app = FastAPI(title="Support Ticket AI (RoBERTa)")

TEAM_MAP = {
    "Authentication": "Auth Team",
    "Payment": "Payments Team",
    "UI Bug": "Frontend Team",
    "Application Bug": "Backend Team",
    "Infrastructure": "DevOps Team",
    "Notification": "Support Team",
    "Feature Request": "Product Team",
    "Performance": "Backend Team",
    "OUT_OF_SCOPE": "Human Review"
}

import re

def match_pattern(text: str, pattern: str) -> bool:

    escaped = re.escape(pattern)
    escaped = escaped.replace(r"\ ", r"\s+")
    regex = rf"\b{escaped}\b"

    return re.search(regex, text, flags=re.IGNORECASE) is not None

KEYWORD_GROUPS = {
    "critical_infra": {
        "weight": 5,
        "patterns": [
            "server down",
            "service unavailable",
            "outage",
            "cannot connect",
            "database error",
            "db error",
            "load balancer",
            "gateway timeout",
            "502",
            "503",
        ]
    },
    "payment_loss": {
        "weight": 5,
        "patterns": [
            "payment deducted",
            "charged twice",
            "money debited",
            "amount deducted",
            "refund not processed",
            "billing mismatch"
        ]
    },
    "app_crash": {
        "weight": 4,
        "patterns": [
            "app crash",
            "crashes",
            "stops working",
            "freezes",
            "hangs",
            "unexpected error"
        ]
    },
    "performance": {
        "weight": 2,
        "patterns": [
            "slow",
            "delay",
            "lag",
            "loading",
            "latency",
            "takes too long"
        ]
    }
}

def choose_priority(
    ticket_text: str,
    category: str,
    category_confidence: float
) -> tuple[str, list[str]]:

    text = ticket_text.lower()
    reasons = []
    score = 0

    if category == "OUT_OF_SCOPE":
        return "Low", ["out_of_scope"]

    keyword_score = 0
    for group, cfg in KEYWORD_GROUPS.items():
        for pattern in cfg["patterns"]:
            if match_pattern(text, pattern):
                keyword_score += cfg["weight"]
                reasons.append(f"group='{group}' (+{cfg['weight']})")
                break

    keyword_score = min(keyword_score, 6)
    score += keyword_score


    category_weight = {
        "Payment": 3,
        "Infrastructure": 3,
        "Authentication": 2,
        "Performance": 2,
        "Application Bug": 2,
        "UI Bug": 1,
        "Notification": 1,
        "Feature Request": 0,
    }.get(category, 0)

    score += category_weight
    reasons.append(f"category='{category}' (+{category_weight})")

    if category_confidence < 0.55:
        score -= 3
        reasons.append("low model confidence (-3)")
    elif category_confidence > 0.75:
        score += 1
        reasons.append("high model confidence (+1)")

    if category in {"UI Bug", "Notification", "Feature Request"}:
        score = min(score, 5) 
        reasons.append("category_ceiling=High")

    score = max(min(score, 10), -5)

    if score >= 8:
        priority = "Critical"
    elif score >= 5:
        priority = "High"
    elif score >= 3:
        priority = "Medium"
    else:
        priority = "Low"

    return priority, reasons



class TicketRequest(BaseModel):
    ticket_text: str

class TicketResponse(BaseModel):
    category: str
    priority: str
    assigned_team: str
    confidence: float

@app.post("/predict", response_model=TicketResponse)
def predict_ticket(req: TicketRequest):
    result = classifier(req.ticket_text)[0]

    category = result["label"]
    confidence = round(float(result["score"]), 4)

    if category == "OUT_OF_SCOPE" or confidence < 0.55:
        return {
            "category": "OUT_OF_SCOPE",
            "priority": "Low",
            "assigned_team": "Human Review",
            "confidence": confidence
        }

    priority, priority_reasons = choose_priority(
        ticket_text=req.ticket_text,
        category=category,
        category_confidence=confidence
    )



    team = TEAM_MAP.get(category, "General Support")

    return {
        "category": category,
        "priority": priority,
        "assigned_team": team,
        "confidence": confidence
    }

@app.get("/health")
def health():
    return {"status": "ok"}
