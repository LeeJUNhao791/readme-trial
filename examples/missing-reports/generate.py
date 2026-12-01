from pathlib import Path

Path("reports/result.txt").write_text("Onboarding complete\n", encoding="utf-8")
print("Wrote reports/result.txt")
