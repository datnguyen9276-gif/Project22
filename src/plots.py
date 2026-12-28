"""Biểu đồ ngày 1. Dùng cùng hàm cho notebook và chương trình dòng lệnh."""
if __package__:
    from .data import save_csv, VN, FIG
else:
    from data import save_csv, VN, FIG
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap


BLUE, GREEN, GOLD, INK = "#2454BB", "#008377", "#B95525", "#172D49"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#C9D6E6",
                     "text.color": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "axes.titleweight": "bold"})


def sheet(title, note, rows=1, cols=1, size=(11, 5.6)):
    fig, axes = plt.subplots(rows, cols, figsize=size, squeeze=False)
    fig.subplots_adjust(left=.095, right=.965, top=1-1.3/size[1], bottom=.95/size[1],
                        wspace=.30, hspace=.64)
    fig.text(.05, 1-.39/size[1], title, size=17, weight="bold")
    fig.text(.05, 1-.70/size[1], note, size=10, color="#45617E")
    fig.text(.05, .20/size[1], "PROJECT 22     /     Nguồn dữ liệu: Cardoso (2013), UCI Wholesale Customers     •     Tính toán của dự án",
             size=8.5, color="#506987")
    for ax in axes.flat:
        ax.grid(axis="y", color="#DFE9F4", linewidth=.7)
        ax.set_axisbelow(True)
    return fig, axes.flatten()


def export(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png", dpi=170, facecolor="white")
    plt.close(fig)


def eda(train):
    q1, q3 = train.quantile(.25), train.quantile(.75)
    iqr = q3 - q1
    low, high = q1 - 1.5*iqr, q3 + 1.5*iqr
    flags = (train < low) | (train > high)
    stats = train.describe().T
    stats["skew"] = train.skew()
    stats["skew_log"] = np.log1p(train).skew()
    stats["lower"] = low
    stats["upper"] = high
    stats["outliers"] = flags.sum()
    save_csv(stats.rename_axis("feature").reset_index(), "eda_train")
    save_csv(train.corr().rename_axis("feature").reset_index(), "correlation")
    marked = train[flags.any(axis=1)].copy()
    marked["flagged_features"] = flags.loc[marked.index].apply(lambda r: ", ".join(r.index[r]), axis=1)
    save_csv(marked.reset_index(), "outliers_train")
    print(f"{len(marked)} khách Train có ít nhất một giá trị ngoài ngưỡng IQR. Giữ lại để phân tích.")
    for data, unit, color, file in [(train, "m.u. mỗi năm", BLUE, "01_hist_raw"),
                                    (np.log1p(train), "log tự nhiên của (1 + chi tiêu)", GREEN, "02_hist_log")]:
        fig, axes = sheet("Phân bố chi tiêu theo nhóm hàng", f"Train   /   {len(train)} khách   •   Trục ngang: {unit}   •   Trục dọc: số khách",
                          2, 3, (12, 7.3))
        for ax, col, label in zip(axes, train.columns, VN):
            ax.hist(data[col], bins=20, color=color, edgecolor="white", linewidth=.7)
            ax.axvline(data[col].median(), color=GOLD, ls="--", lw=1.5, label="Trung vị")
            ax.set_title(label, loc="left", fontsize=11)
            ax.tick_params(labelsize=8)
            ax.legend(frameon=False, fontsize=8)
        export(fig, file)

    fig, (ax,) = sheet("Chi tiêu lớn xuất hiện ở cả sáu nhóm hàng",
                       "Train   /   Chấm tròn nằm ngoài râu hộp theo quy tắc 1,5 × IQR. Đường cam biểu thị trung vị.")
    fig.subplots_adjust(left=.19)
    ax.boxplot(train.to_numpy(), orientation="horizontal", tick_labels=VN, patch_artist=True, widths=.56,
               boxprops=dict(facecolor="#CCE0FE", color=BLUE), medianprops=dict(color=GOLD, lw=2),
               flierprops=dict(marker="o", markeredgecolor=BLUE, markersize=4, alpha=.6))
    ax.grid(False)
    ax.grid(axis="x", color="#DFE9F4")
    ax.set_xlabel("Chi tiêu năm (m.u.)")
    export(fig, "03_boxplot")

    fig, (ax,) = sheet("Tương quan giữa các khoản chi", "Train   /   Hệ số Pearson trên số tiền gốc, từ −1 đến 1.",
                       size=(9.5, 7.1))
    fig.subplots_adjust(left=.21, bottom=.22)
    r = train.corr().to_numpy()
    ax.grid(False)
    ax.imshow(r, cmap=LinearSegmentedColormap.from_list("p22", ["#BF4C17", "#F4F7FB", "#1F4EAA"]),
              vmin=-1, vmax=1, aspect="auto")
    ax.set_yticks(range(6), VN)
    ax.set_xticks(range(6), VN, rotation=21, ha="right")
    for (i, j), v in np.ndenumerate(r):
        ax.text(j, i, f"{v:.2f}" if abs(v) >= .005 else "0.00", ha="center", va="center",
                color="white" if abs(v)>.61 else INK)
    export(fig, "04_correlation")
    return stats


def draw_results(comp, main, stability):
    k = main.k.to_numpy()
    fig, (ax,) = sheet("So sánh hai cách xử lý dữ liệu",
                       "Cùng chấm trên Validation đã log và chuẩn hóa   •   Trung bình 10 seed   •   n_init = 10")
    for dx, name, color, label in [(-.18, "raw", BLUE, "Học trên dữ liệu gốc"),
                                    (.18, "log_scale", GREEN, "Học sau log1p và chuẩn hóa")]:
        bars = ax.bar(k+dx, comp[name], .35, color=color, label=label)
        ax.bar_label(bars, fmt="%.3f", padding=4, fontsize=9)
    ax.set(xticks=k, xlabel="Số cụm K", ylabel="Silhouette trong không gian chung", ylim=(0,.36))
    ax.legend(frameon=False, ncol=2, loc="upper right")
    export(fig, "05_comparison")

    fig, axes = sheet("Chọn số cụm theo độ gọn và độ tách biệt",
                      "Sau log1p và chuẩn hóa   •   Trung bình 10 seed   •   n_init = 10   •   Vùng màu biểu thị ±1 độ lệch chuẩn",
                      cols=2, size=(12, 5.8))
    for ax, metric, title, color, fmt in zip(axes, ["inertia", "sil"],
            ["Inertia trên Train", "Silhouette trên Validation"], [BLUE, GREEN], [".0f", ".3f"]):
        y = main[metric+"_mean"].to_numpy()
        sd = main[metric+"_sd"].to_numpy()
        ax.set_title(title, loc="left", fontsize=12, pad=12)
        ax.plot(k, y, "o-", color=color, lw=2)
        ax.fill_between(k, y-sd, y+sd, color=color, alpha=.15)
        ax.set(xticks=k, xlabel="Số cụm K", xlim=(1.65,8.35))
        ax.margins(y=.2)
        for a,b in zip(k,y):
            ax.annotate(format(b,fmt), (a,b), xytext=(0,10), textcoords="offset points",
                        ha="center", fontsize=9, color=color,
                        bbox=dict(facecolor="white", edgecolor="none", pad=.8, alpha=.93))
    export(fig, "06_elbow_silhouette")

    fig, (ax,) = sheet("Độ ổn định khi thay đổi cách khởi tạo",
                       "Validation   /   ARI trung bình của 45 cặp seed ở mỗi cấu hình. Gần 1 nghĩa là kết quả phân nhóm gần nhau.")
    for n, color, marker in [(1, GOLD, "s"), (10, BLUE, "o"), (20, GREEN, "^")]:
        part = stability[stability.n_init == n]
        ax.plot(part.k, part.ari_mean, label=f"n_init = {n}", color=color, marker=marker, lw=2)
    ax.set(xticks=k, xlabel="Số cụm K", ylabel="ARI trung bình", ylim=(0, 1.08))
    ax.legend(frameon=False, ncol=3, loc="lower left")
    export(fig, "07_stability")
