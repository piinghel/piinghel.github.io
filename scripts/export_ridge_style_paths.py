"""Export Ridge momentum risk-share and earnings paths for the factor-risk article."""
import argparse
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import polars as pl
from blog_charts import write_chart
from figure_svg import save_svg, svg_path


def render_fallback(frame, key, label, output, arms, dark, mobile):
    ink, accent, grid = (("#d7deda","#85b9aa","#36404a") if dark
                         else ("#27322f","#427a70","#dbe1e1"))
    settings = {"font.size":10,"text.color":ink,"xtick.color":ink,"ytick.color":ink,
                "axes.labelcolor":ink,"svg.fonttype":"none","svg.hashsalt":"factor-risk-sizing"}
    with plt.rc_context(settings):
        fig,axis = plt.subplots(figsize=(4.4 if mobile else 8.2,2.35))
        fig.subplots_adjust(left=.17 if mobile else .095,right=.98,top=.72,bottom=.18)
        for (arm,name,_,ls),color in zip(arms[:2],(ink,accent),strict=True):
            book=frame.filter(pl.col("arm")==arm)
            axis.plot(book["as_of"],book[key],label=name,color=color,ls=ls,lw=1.35)
        axis.legend(loc="lower left",bbox_to_anchor=(0,1.0),ncol=2,frameon=False,borderaxespad=0)
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0,pad=4)
        axis.grid(axis="y",color=grid,lw=.6)
        axis.text(0,1.13,label,transform=axis.transAxes,ha="left",va="bottom",fontsize=10)
        axis.xaxis.set_major_locator(mdates.YearLocator(10 if mobile else 5))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        save_svg(fig,svg_path(output,mobile=mobile,dark=dark),transparent=True)


def export(monthly, output, arms, measures):
    frame=pl.read_csv(monthly,try_parse_dates=True,schema_overrides={"arm":pl.String}).sort("arm","as_of")
    for key,slug,label in measures:
        data=frame.drop_nulls(subset=[key])
        dates=data.filter(pl.col("arm")=="usual")["as_of"].to_list()
        lines=[]
        for i,(arm,name,role,_) in enumerate(arms):
            group=data.filter(pl.col("arm")==arm)
            if group["as_of"].to_list()!=dates or not group[key].is_finite().all():
                raise ValueError(f"Missing monthly observations on {arm} for {key}")
            lines.append(dict(id="book_"+arm,label=name,role=role,values=group[key].to_list(),
                              dash=("solid","dash","dot","dashdot")[i],visible=i<2))
        iso=[d.isoformat() for d in dates]
        write_chart(output/(slug+".json"),iso,lines,{slug:dict(kind="values",unit=label,
                    series=[s["id"] for s in lines],statistics=False,showLegend=False,directLabels=True,
                    episodes=[["Through 2021",iso[0],"2021-12-31"],["2022–2026","2022-01-01",iso[-1]]])})
        for dark in (False,True):
            for mobile in (False,True):
                render_fallback(data,key,label,output/slug,arms,dark,mobile)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("monthly",type=Path)
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    export(args.monthly,args.output,
        [("usual","Usual shrinkage","strategy","-"),("20","20% budget","cash","--"),
         ("25","25% budget","long",":"),("30","30% budget","hedged","-.")],
        [("momentum_risk","momentum-risk-share","Momentum risk share (%)"),
         ("momentum_pnl","momentum-pnl","Momentum P&L (points)")])
