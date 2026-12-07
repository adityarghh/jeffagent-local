from pathlib import Path

p = Path("app.py")
src = p.read_text(encoding="utf-8")

# 1. Remove num_predict cap while keeping temperature
src = src.replace(
    'options={"num_predict": 45, "temperature": 0.9}',
    'options={"temperature": 0.9}',
)

# 2. Remove the "Max 12 words." limit from SYSTEM_MSG
src = src.replace(
    '"Reply like Adi\'s close friend in a quick chat. Max 12 words. "',
    '"Reply like Adi\'s close friend in a natural chat. Match length to whatever we\'re talking about—short for quick texts, longer when we\'re actually getting into something. "',
)

p.write_text(src, encoding="utf-8")
print("Removed length cap from app.py")
