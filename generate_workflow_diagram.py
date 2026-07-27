"""
generate_workflow_diagram.py
-----------------------------
Generates workflow.png — a visual diagram of the end-to-end software
pipeline, from plastic sample to GUI display. Run once to (re)generate
the image used in the README.

Run:
    python generate_workflow_diagram.py
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

STAGES = [
    "Plastic Sample",
    "NIR Hardware\n(LED + Sensor + ADC + ESP32)",
    "Sensor Reading",
    "Preprocessing",
    "Random Forest\nModel",
    "Prediction",
    "GUI Display",
]

COLORS = [
    "#6366F1", "#3B82F6", "#22C55E", "#F59E0B", "#A855F7", "#EF4444", "#14B8A6"
]


def main():
    fig, ax = plt.subplots(figsize=(6, 12))
    ax.axis("off")

    box_w, box_h = 4.0, 1.0
    gap = 0.7
    x = 1.0

    for i, (stage, color) in enumerate(zip(STAGES, COLORS)):
        y = (len(STAGES) - 1 - i) * (box_h + gap)

        box = patches.FancyBboxPatch(
            (x, y), box_w, box_h,
            boxstyle="round,pad=0.08,rounding_size=0.15",
            linewidth=0, facecolor=color, alpha=0.9,
        )
        ax.add_patch(box)
        ax.text(x + box_w / 2, y + box_h / 2, stage, ha="center", va="center",
                 fontsize=11, fontweight="bold", color="white")

        if i < len(STAGES) - 1:
            arrow_y_start = y
            arrow_y_end = y - gap
            ax.annotate(
                "", xy=(x + box_w / 2, arrow_y_end + 0.05),
                xytext=(x + box_w / 2, arrow_y_start),
                arrowprops=dict(arrowstyle="-|>", color="#9CA3AF", lw=2),
            )

    ax.set_xlim(0, x * 2 + box_w)
    ax.set_ylim(-gap, len(STAGES) * (box_h + gap))
    ax.set_title("Handheld Plastic Detector — Software Workflow", fontsize=13, fontweight="bold", pad=20)

    fig.tight_layout()
    fig.savefig("workflow.png", dpi=180, facecolor="#0F1117")
    print("workflow.png generated.")


if __name__ == "__main__":
    main()
