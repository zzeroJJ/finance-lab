from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["axes.unicode_minus"] = False

rows = [
    ("R0285*", 13.40, 55.14, "ens", (12.5, 58.6, "right")),
    ("R0283*", 14.09, 54.64, "ens", (12.5, 56.5, "right")),
    ("R0286*", 14.14, 53.19, "ens", (12.5, 54.4, "right")),
    ("R0152", 17.20, 51.10, "cand", (12.5, 52.1, "right")),
    ("R0266", 19.76, 53.30, "watch", (22.6, 53.6, "left")),
    ("R0284*", 16.27, 50.08, "ens", (22.6, 51.7, "left")),
    ("R0131", 19.93, 53.27, "cand", (22.6, 49.8, "left")),
    ("R0279", 20.90, 50.92, "watch", (22.6, 47.9, "left")),
    ("R0192", 18.63, 47.24, "cand", (22.6, 46.0, "left")),
    ("R0281", 19.69, 42.25, "watch", (22.6, 44.1, "left")),
    ("BTC 바이앤홀드", 52.97, 49.49, "bh", (50.4, 51.6, "right")),
    ("C005 같은 거래소 캐리", 0.43, 7.39, "carry", (2.6, 11.2, "left")),
    ("C006 교차 거래소 캐리", 0.71, 7.45, "carry", (2.6, 4.6, "left")),
]

style = {
    "ens": dict(marker="^", color="#eb6834", label="앙상블 4건 (선택 편향 있음)"),
    "cand": dict(marker="o", color="#4269d0", label="PASS-cand 3건 (이관, 재검증 전)"),
    "watch": dict(marker="s", color="#a463f2", label="WATCH 3건 (이관, 재검증 전)"),
    "bh": dict(marker="P", color="#111111", label="BTC 바이앤홀드"),
    "carry": dict(marker="D", color="#3ca951", label="델타중립 펀딩 캐리 (C005·C006)"),
}

fig, ax = plt.subplots(figsize=(15, 9), dpi=150)

xs = np.linspace(0, 58, 300)
for k in (1, 2, 4):
    ax.plot(xs, k * xs, ls=(0, (5, 5)), lw=1.0, color="#bbbbbb", zorder=1)

ax.text(15.6, 60.2, "Calmar 4", fontsize=10, color="#999999", ha="left", va="center")
ax.text(31.4, 60.2, "Calmar 2", fontsize=10, color="#999999", ha="left", va="center")
ax.text(54.2, 55.6, "Calmar 1", fontsize=10, color="#999999", ha="left", va="center")

for name, mdd, cagr, g, (lx, ly, ha) in rows:
    st = style[g]
    hollow = name.startswith("C006")
    ax.scatter(mdd, cagr, marker=st["marker"], s=150, color="white" if hollow else st["color"],
               edgecolor=st["color"] if hollow else "white", linewidth=1.6 if hollow else 1.2, zorder=4)
    ax.annotate(name, xy=(mdd, cagr), xytext=(lx, ly), textcoords="data",
                fontsize=11, color=st["color"], ha=ha, va="center", zorder=5,
                fontweight="bold" if g in ("bh", "carry") else "normal",
                arrowprops=dict(arrowstyle="-", lw=0.8, color=st["color"], alpha=0.55,
                                shrinkA=2, shrinkB=7))

ax.set_xlim(0, 58)
ax.set_ylim(0, 62)
ax.set_xlabel("최대낙폭 |MDD| (%). 왼쪽이 낙폭 작음", fontsize=12.5)
ax.set_ylabel("CAGR (%). 위가 수익 큼", fontsize=12.5)
ax.grid(alpha=0.22, lw=0.6)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)

ax.set_title("CAGR 대 최대낙폭: 후보 상위 10건 + 바이앤홀드 + C005·C006 캐리",
             fontsize=17, pad=54, loc="left", x=-0.055)
ax.text(-0.055, 1.052, "창 2023-01-01~2026-10-31. CAGR·MDD는 일별 수익률 기준. 캐리 두 건은 같은 창으로 다시 계산.",
        transform=ax.transAxes, fontsize=11, color="#555555")
ax.text(-0.055, 1.014, "* B45 앙상블 4건은 HOLD 성적을 본 뒤 멤버를 골랐다(선택 편향). 후보 10건 모두 HOLD는 탐색 구간이다.",
        transform=ax.transAxes, fontsize=10.5, color="#eb6834")

handles = [Line2D([], [], ls="", marker=style[g]["marker"], markersize=9,
                  markerfacecolor=style[g]["color"], markeredgecolor="white", label=style[g]["label"])
           for g in ["cand", "watch", "ens", "bh", "carry"]]
ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=11.5)

fig.tight_layout()
out = Path(__file__).resolve().parent / "20261114_cagr_mdd_top10.png"  # 차트는 스크립트 옆에 쓴다(D-0062)
fig.savefig(out, bbox_inches="tight")
print("wrote", out)
