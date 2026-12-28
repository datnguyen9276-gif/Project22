"""Biểu đồ bổ sung cho notebook. Không tải hoặc chạy lại mô hình."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
import numpy as np

from .data import FIG

INK, TEAL, ORANGE, PAPER = "#143e39", "#06766d", "#d36126", "#fffdf6"


def profiles_figure(data):
    pts = np.asarray(data["points"]["validation"])
    labels = np.asarray([m["validation"]["labels"] for m in data["methods"]])
    diff = labels.max(axis=0) != labels.min(axis=0)
    fig, axes = plt.subplots(1, 3, figsize=(13, 5.3), sharex=True, sharey=True)
    fig.subplots_adjust(left=.065, right=.98, bottom=.24, top=.73, wspace=.13)
    fig.text(.045, .91, "Cùng 66 khách xác thực, ba cách chia nhóm", weight="bold", fontsize=19)
    fig.text(.045, .845, f"{diff.sum()} khách có ít nhất một kết quả khác nhau. "
             "Màu nhóm đã được đồng bộ theo K-Means trên tập huấn luyện.", fontsize=11)
    for i, (ax, m) in enumerate(zip(axes, data["methods"])):
        for group, color in enumerate([TEAL, ORANGE]):
            mask = labels[i] == group
            ax.scatter(pts[mask,1], pts[mask,2], s=41, color=color,
                       edgecolor="white", linewidth=.7, zorder=2)
        ax.scatter(pts[diff,1], pts[diff,2], s=102, facecolor="none", edgecolor=INK, lw=1.15, zorder=3)
        ax.set_title(m["name"] + "   ·   " + " / ".join(map(str, m["validation"]["sizes"])),
                     loc="left", weight="bold", pad=10)
        ax.set_xlabel(f"PC1 ({100 * data['variance'][0]:.1f}%)")
        ax.grid(color="#d8e2d9", linestyle=":", zorder=1)
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.set_aspect("equal", adjustable="box")
    axes[0].set_ylabel(f"PC2 ({100 * data['variance'][1]:.1f}%)")
    keys = [Line2D([], [], marker="o", ls="", color=c, label="Cụm "+str(i))
            for i, c in enumerate([TEAL, ORANGE])]
    keys.append(Line2D([], [], marker="o", ls="", color=INK, markerfacecolor="none",
                       label="Có bất đồng"))
    fig.legend(handles=keys, loc="lower center", bbox_to_anchor=(.5,.065), ncol=3, frameon=False)
    fig.text(.5, .027, "PCA chỉ dùng để vẽ. Các chỉ số đo trên 6 chiều sau log1p và chuẩn hóa.",
             ha="center", fontsize=10)
    return fig


def ward_figure(data):
    tree = data["ward"]
    fig, ax = plt.subplots(figsize=(11, 5.9))
    fig.subplots_adjust(left=.09, right=.97, top=.79, bottom=.21)
    fig.text(.05, .91, "Cây phân cụm Ward trên 308 khách huấn luyện", fontsize=18, weight="bold")
    fig.text(.05, .845, "Cắt giữa hai lần gộp cuối để tạo hai nhóm. Mỗi số dưới cây là số khách trong một nhánh con.", fontsize=11)
    leaves = tree["leaves"]
    pos = np.arange(len(leaves))*10+5
    divider = next(i*10 for i in range(1, len(leaves)) if leaves[i]["label"] != leaves[0]["label"])
    palette = [TEAL, ORANGE]
    for xs, ys in zip(tree["x"], tree["y"]):
        mid = np.mean(xs)
        label = leaves[0 if mid < divider else -1]["label"]
        color = palette[label]
        if max(ys) > tree["cut"]:
            for x, y, leaf in zip([xs[0],xs[-1]], [ys[0],ys[-1]], [leaves[0],leaves[-1]]):
                ax.plot([x,x], [y,tree["cut"]], color=palette[leaf["label"]], lw=2.2)
            ys = np.maximum(ys, tree["cut"])
            color = INK
        ax.plot(xs, ys, color=color, lw=2.2)
    ax.axhline(tree["cut"], ls="--", color=INK, lw=1.1)
    ax.text(0, tree["cut"]+.8, f"Mức cắt {tree['cut']:.2f}".replace(".", ","), weight="bold")
    ax.set_xticks(pos, [x["n"] for x in leaves])
    for tick, leaf in zip(ax.get_xticklabels(), leaves):
        tick.set_color(palette[leaf["label"]])
        tick.set_weight("bold")
    ax.set_ylabel("Độ cao gộp Ward")
    ax.set_xlabel("Số khách của từng nhánh con")
    ax.set_xlim(0, 10*len(leaves))
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color="#d8e2d9", linestyle=":")
    keys = [Line2D([], [], color=palette[i], lw=3, label=f"Cụm {i} · {n} khách")
            for i, n in enumerate(data["methods"][1]["train"]["sizes"])]
    fig.legend(handles=keys, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(.5,.035))
    return fig


def render(data, directory=FIG):
    out = Path(directory)
    out.mkdir(exist_ok=True, parents=True)
    with plt.rc_context({"font.family":"DejaVu Sans", "text.color":INK,
                        "axes.labelcolor":INK, "axes.titlecolor":INK, "axes.edgecolor":"#bdccc2",
                        "axes.facecolor":PAPER, "figure.facecolor":PAPER, "xtick.color":INK, "ytick.color":INK}):
        for name, build in (("12_validation_models",profiles_figure), ("13_ward_tree",ward_figure)):
            fig = build(data)
            fig.savefig(out/(name+".png"), dpi=135)
            plt.close(fig)
