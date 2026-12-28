"""Tạo lại hình từ bảng đã lưu mà không chạy lại Test."""
import numpy as np
import pandas as pd
from .data import OUT, FEATURES, VN
from .plots import sheet, export, BLUE, GREEN, GOLD, INK
from .segment import read_bundle

COLORS = [BLUE,GREEN]
NAMES = ["Cụm 0 · Tạp hóa và sữa", "Cụm 1 · Đồ tươi và đông lạnh"]


def figures():
    model = read_bundle()
    p = pd.read_csv(OUT/"exp4_profiles.csv").query("k==2").set_index("cluster")
    fig,(ax,) = sheet("Hai nhóm khác nhau ở những khoản chi nào?",
          "Train   /   Trung vị từng khoản chi theo năm trên thang tiền gốc (m.u.)",size=(11,6.5))
    fig.subplots_adjust(left=.18,right=.90,top=.73)
    y = np.arange(len(VN))
    for i in range(2):
        bars=ax.barh(y + (i-.5)*.36, p.loc[i,FEATURES],.34,color=COLORS[i],label=NAMES[i])
        ax.bar_label(bars,labels=[f"{v:,.1f}".replace(","," ").replace(".",",").removesuffix(",0")
                                  for v in p.loc[i,FEATURES]],padding=5,fontsize=9)
    ax.set(yticks=y,yticklabels=VN,xlim=(0,13500))
    ax.grid(False)
    ax.grid(axis="x",color="#DFE9F4")
    ax.invert_yaxis()
    ax.legend(loc="lower left",bbox_to_anchor=(0,1.01),frameon=False,ncol=2)
    export(fig,"08_profile")

    fig,axes=sheet("Kênh và khu vực của từng cụm",
        "Train   /   Tỷ lệ trong mỗi cụm. Hai thuộc tính này chỉ dùng để mô tả sau khi gán nhóm.",
        rows=2,size=(11,6.4))
    fig.subplots_adjust(left=.18,hspace=.95,top=.69,bottom=.14)
    for ax,key,names in zip(axes,["Channel","Region"],[["HoReCa","Bán lẻ"],["Lisbon","Oporto","Khu vực khác"]]):
        left = np.zeros(2)
        for j, label in enumerate(names):
            widths = 100*p[f"{key}_{j+1}"].values/p["count"].values
            bars=ax.barh([0,1],widths,left=left,color=[BLUE,GREEN,"#5A479A"][j],label=label,height=.68)
            ax.bar_label(bars,labels=[f"{v:.1f}%" for v in widths],label_type="center",color="white",fontsize=9)
            left+=widths
        ax.set(yticks=[0,1],yticklabels=["Cụm 0   (130)","Cụm 1   (178)"],xticks=[],xlim=(0,100))
        ax.invert_yaxis()
        ax.grid(False)
        ax.legend(loc="lower left",bbox_to_anchor=(0,1),ncol=3,frameon=False)
    export(fig,"09_context")

    t = pd.read_csv(OUT/"diagnostics_train.csv")
    pca = model["pca"]
    r = pca.explained_variance_ratio_*100
    centers = pca.transform(model["pipeline"]["km"].cluster_centers_)
    fig,(ax,) = sheet("Hai phân khúc trên mặt phẳng PCA",
        f"Train   /   Hai trục giữ {r.sum():.2f}% phương sai. K-Means gán cụm trong không gian 6 chiều.",
        size=(11,7.4))
    fig.subplots_adjust(top=.74,bottom=.17)
    for i in [0,1]:
        pts=t[t.cluster==i]
        ax.scatter(pts.PC1,pts.PC2,label=NAMES[i],color=COLORS[i],alpha=.7,s=34,
                   marker=["o","^"][i],edgecolors="white",linewidths=.4)
    ax.scatter(*centers.T,marker="X",color=GOLD,s=180,edgecolor="white",label="Tâm cụm")
    ax.legend(ncol=3,frameon=False,loc="lower left",bbox_to_anchor=(0,1))
    ax.set(xlabel=f"PC1 ({r[0]:.2f}%)",ylabel=f"PC2 ({r[1]:.2f}%)")
    export(fig,"10_pca")

    t = pd.read_csv(OUT/"diagnostics_test.csv")
    fig,axes=sheet("Khi nào cần xem lại kết quả gán cụm?",
        "Test   /   Mỗi chấm là một khách. Phần bên trái đường đứt nét là vùng gần ranh giới, phía trên đường ngang là vùng xa tâm.",
        cols=2,size=(12,6))
    fig.subplots_adjust(top=.74,bottom=.20,wspace=.20)
    for i, ax in enumerate(axes):
        pts=t[t.cluster==i]
        limit=model["profiles"][i]["far_threshold"]
        ax.axvspan(0,10,color="#FFEDCF")
        ax.axhspan(limit,7.4,color="#FCE7E2")
        ax.axvline(10,c=GOLD,ls="--",lw=1)
        ax.axhline(limit,c=GOLD,lw=1)
        ax.scatter(100*pts.gap,pts.distance,color=COLORS[i],s=33,edgecolors="white",linewidths=.5)
        for _, row in pts[pts.row_id.isin([285,76,155,295,141])].iterrows():
            ax.annotate(str(int(row.row_id)),(row.gap*100,row.distance),xytext=({76:7,155:-25}.get(row.row_id,5),6),
                        textcoords="offset points",fontsize=9)
        ax.set_title(f"Cụm {i}   /   {len(pts)} khách",loc="left",pad=10)
        ax.set(xlim=(0,85),ylim=(0,7.4),xlabel="Chênh lệch tương đối giữa hai khoảng cách (%)")
        ax.text(83,limit+.1,f"P95 = {limit:.2f}",ha="right",color=GOLD,fontsize=9)
    axes[0].set_ylabel("Khoảng cách tới tâm gần nhất")
    export(fig,"11_diagnostics")


if __name__ == "__main__":
    figures()
