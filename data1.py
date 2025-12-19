import random
import pandas as pd
from faker import Faker

fake = Faker()

categories = {
    "Payment": "Payments Team",
    "Authentication": "Auth Team",
    "UI Bug": "Frontend Team",
    "Application Bug": "Backend Team",
    "Infrastructure": "DevOps Team",
    "Notification": "Support Team",
    "Feature Request": "Product Team",
    "Performance": "Backend Team"
}

priorities = ["Low", "Medium", "High", "Critical"]

# Expanded templates for each category
templates = {
    "Payment": [
        "Payment failed", "Transaction not completed", "Refund not processed",
        "Payment didn't go through", "Unable to pay", "Transaction error",
        "Charged twice", "Invoice not generated", "Payment gateway issue",
        "Billing mismatch", "Cannot add card", "Payment confirmation missing"
    ],
    "Authentication": [
        "Unable to login", "Password reset issue", "Account locked",
        "Login failed", "Cannot sign in", "Authentication error",
        "OTP not received", "Two-factor auth failed", "Session expired",
        "Cannot change password", "Account verification failed", "Login timeout"
    ],
    "UI Bug": [
        "UI misaligned", "Button not clickable", "Text overlapping",
        "Screen layout broken", "Interface glitch", "Visual bug",
        "Dropdown not working", "Wrong color scheme", "Menu not responding",
        "Scrollbar missing", "Responsive design issue", "Icons misaligned"
    ],
    "Application Bug": [
        "App crashes", "Feature not working", "Unexpected error",
        "Application stops", "App freezes", "Bug in application",
        "Function not available", "Error message displayed", "Unexpected logout",
        "App hangs on start", "Data not saving", "App closes unexpectedly"
    ],
    "Infrastructure": [
        "Server down", "High CPU usage", "Database error",
        "Server outage", "Infrastructure issue", "Network failure",
        "Latency high", "Memory leak", "Disk full",
        "Cannot connect to server", "Service unavailable", "Load balancer error"
    ],
    "Notification": [
        "Email not received", "OTP delayed", "Push notification failed",
        "Alerts not sent", "Notification missing", "Message not delivered",
        "Reminder not triggered", "SMS not sent", "Alert shows error",
        "Notification sound missing", "Delayed notification", "Push fails on Android"
    ],
    "Feature Request": [
        "Request new feature", "Need enhancement", "Add new option",
        "Feature suggestion", "New functionality request", "Product improvement",
        "Add dark mode", "Customizable dashboard", "Export data option",
        "Integration with X service", "Additional reporting", "More filters"
    ],
    "Performance": [
        "App slow", "Page loading delay", "Slow response time",
        "Performance issue", "Lag in application", "System sluggish",
        "High memory usage", "CPU spikes", "Slow database queries",
        "Page freezes", "Long wait time", "Performance degradation"
    ]
}

# Expanded out-of-scope phrases
# Static out-of-scope examples
out_of_scope = [
    "hello", "how are you", "tell me a joke", "what is your name",
    "good morning", "random text", "thank you", "just saying hi",
    "let's chat", "what time is it", "do you know AI?", "who is the president?",
    "sing me a song", "play music", "I love movies", "how's the weather today?"
]

# Add 2000 random sentences from Faker
out_of_scope += [fake.sentence() for _ in range(2000)]


fillers = ["please", "can you", "I think", "somehow", "suddenly", "urgent", "quickly", "not working", "FYI", "ASAP"]

data = []
ticket_id = 1
samples_per_category = 5000  # high volume per category for robustness

# Generate synthetic category tickets
for category, team in categories.items():
    for _ in range(samples_per_category):
        # Combine multiple templates
        text = " and ".join(random.sample(templates[category], k=random.randint(1, 3)))
        # Add filler words
        if random.random() < 0.5:
            text = f"{random.choice(fillers)} {text}"
        if random.random() < 0.3:
            text = text.lower()
        if random.random() < 0.2:
            # typos / leetspeak
            text = text.replace("a", "@").replace("e", "3").replace("i", "1").replace("o", "0")
        priority = random.choices(priorities, weights=[0.25,0.4,0.25,0.1], k=1)[0]
        data.append([ticket_id, text, category, priority, team])
        ticket_id += 1

# Generate out-of-scope tickets
for text in out_of_scope * 5:  # Multiply to create volume
    if random.random() < 0.5:
        text = f"{random.choice(fillers)} {text}"
    if random.random() < 0.2:
        text = text.lower()
    data.append([ticket_id, text, "OUT_OF_SCOPE", "Low", "N/A"])
    ticket_id += 1

df = pd.DataFrame(data, columns=["ticket_id", "ticket_text", "category", "priority", "team"])
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

df.to_csv("support_tickets_huge.csv", index=False)
print("✅ Huge dataset generated: support_tickets_huge.csv")
print(f"Total rows: {len(df)}")
print("Category distribution:\n", df['category'].value_counts())
