from pathlib import Path
import matplotlib.pyplot as plt
metrics = {"Accuracy": 0.833, "Precision": 1.0, "Recall": 0.667, "F1-score": 0.8}
plt.figure(figsize=(8, 5))
plt.bar(metrics.keys(), metrics.values())
plt.ylim(0, 1.05)
plt.ylabel("Score")
plt.title("Phishing Detection Evaluation Metrics")
for i, v in enumerate(metrics.values()):
    plt.text(i, v + 0.02, f"{v:.3f}", ha="center")
Path("/mnt/data/phishing_capstone_app/design").mkdir(exist_ok=True)
plt.tight_layout()
plt.savefig("/mnt/data/phishing_capstone_app/design/evaluation_metrics_chart.png", dpi=160)
print('[OK] chart')
