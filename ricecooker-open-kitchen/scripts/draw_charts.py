"""Render the public share cards. Requires Matplotlib and Noto Sans CJK."""
import csv
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import dates as md
from matplotlib.ticker import StrMethodFormatter

ROOT = Path(__file__).resolve().parents[1]
BG, INK, TEAL, RED, MUTED = "#f7f4eb", "#172d29", "#08776c", "#af4731", "#52645e"
plt.rcParams.update({"font.family": ["Noto Sans CJK JP", "sans-serif"], "axes.unicode_minus": False,
                     "axes.facecolor": BG, "figure.facecolor": BG, "text.color": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": MUTED})
def rows(name):
    with (ROOT / "data" / name).open() as f:
        return list(csv.DictReader(f))
def card(title, subtitle):
    fig, ax = plt.subplots(figsize=(10, 6.3))
    fig.subplots_adjust(left=.11,right=.95,top=.73,bottom=.24)
    fig.text(.075,.93,"RICECOOKER   /   OPEN KITCHEN",size=10,color=TEAL,weight="bold")
    fig.text(.075,.82,title,size=24,weight="bold")
    fig.text(.077,.76,subtitle,size=11,color=MUTED)
    ax.spines[["top","right","left"]].set_visible(False)
    ax.grid(axis="y",color="#d9ded3",linewidth=.8)
    ax.set_axisbelow(True)
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    return fig,ax
def export(fig,name,foot):
    fig.text(.075,.105,foot,fontsize=10,color=INK)
    fig.text(.075,.048,"来源  ·  单账户 Binance 合约导出，UTC+8  /  Ricecooker Open Kitchen   ·   2026.12.04",fontsize=9,color=MUTED)
    fig.savefig(ROOT/"charts"/name,dpi=165)
    plt.close(fig)
def pnl():
    items=rows("2022-daily.csv")
    fig,ax=card("一年赚了多少，要看从哪一天读起","2022  /  120 个有损益记录日的末次累计值，单位 USDT")
    x=[datetime.fromisoformat(i["date_utc8"]) for i in items]
    y=[float(i["cumulative_recorded_net_realized_usdt"]) for i in items]
    for group in ([i for i,t in enumerate(x) if t.month<9],[i for i,t in enumerate(x) if t.month>10]):
        ax.plot([x[i] for i in group],[y[i] for i in group],color=TEAL,lw=1.8,marker=".",ms=3)
    ax.axvspan(datetime(2022,9,1),datetime(2022,11,1),color="#e2e3d8")
    ax.text(datetime(2022,10,1),23000,"9–10 月\n无损益记录",ha="center",fontsize=9,color=MUTED)
    ax.set_xlim(datetime(2022,1,1),datetime(2022,12,31))
    ax.xaxis.set_major_locator(md.MonthLocator(bymonth=[1,3,5,7,9,11]));ax.xaxis.set_major_formatter(md.DateFormatter("%m"))
    ax.set_xlabel("月份");ax.set_ylim(-5500,48000)
    peak=y.index(max(y)); ax.annotate("日末高点 42,416.65",(x[peak],y[peak]),xytext=(-104,5),textcoords="offset points",size=9)
    ax.plot(x[-1],y[-1],"o",color=RED,ms=5)
    ax.annotate("末次 +6,251.87",(x[-1],y[-1]),xytext=(-65,-22),textcoords="offset points",color=RED,size=9)
    export(fig,"2022-pnl-card.png","盘中口径另计：12/04 高点 42,468.84，12/23 后续低点 738.45。图中连线仅连接观测点。\n未计浮盈亏，BNB 手续费未折价。无法据此计算账户权益回撤或跟单者收益。")
def fees():
    r=rows("2022-monthly.csv");obs=[a for a in r if a["pnl_records_present"]=="true"]
    fig,ax=card("十二月赚到了毛利，却留下净亏","2022  /  每月毛已实现盈亏与现金费用，单位 USDT")
    for key,offset,label,c in [("realized_gross_usdt",-.18,"毛已实现盈亏",TEAL),("commission_usdt",.18,"USDT 手续费",RED)]:
        ax.bar([int(a["month"][-2:])+offset for a in obs],[float(a[key]) for a in obs],width=.32,color=c,label=label)
    ax.axhline(0,color=MUTED,lw=.8);ax.axvspan(8.5,10.5,color="#e2e3d8",zorder=0);ax.text(9.5,-5000,"无记录",ha="center",fontsize=9)
    ax.set_xticks(range(1,13));ax.legend(frameon=False,ncol=2,loc="upper center",bbox_to_anchor=(.50,1.04))
    ax.set_xlabel("月份");ax.set_ylim(-9100,9400)
    export(fig,"2022-fees-card.png","12 月：毛利 +5,693.73，手续费 −7,622.82，资金费 +44.66，净额 −1,884.43。\n全年 USDT 手续费 / 毛已实现盈亏 = 74.06%。另付 15.50129162 BNB，未折入图中。")
if __name__=="__main__":
    pnl()
    fees()
