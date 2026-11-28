"""Render a single portfolio's common-scale family risk and P&L histories."""
import argparse
import json
import math
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np
import polars as pl


def draw(frame, families, measure, suffix, dest, mobile, dark, svg):
    original=frame.drop_nulls(subset=[families[0][0]+"_"+measure]).sort("as_of")
    ncol=1 if mobile else 2
    nrow=math.ceil(len(families)/ncol)
    fig,axes=plt.subplots(nrow,ncol,sharex=True,sharey=True,squeeze=False,figsize=(4.2 if mobile else 10.2,nrow*(1.18 if mobile else 1.38)))
    fig.subplots_adjust(left=.14 if mobile else .07,right=.98,top=.975,bottom=.035 if mobile else .055,hspace=.42,wspace=.15)
    ink,line,pos,neg,grid=(("#dce6e4","#adc7c4","#365751","#684b42","#303b40") if dark else ("#233b40","#28595c","#a6cdc5","#e2ae96","#e4e8e7"))
    vals=original.select([k+"_"+measure for k,_ in families]).to_numpy()
    lower,upper=np.nanmin(vals),np.nanmax(vals)
    span=upper-lower or 1.
    for axis,(k,label) in zip(axes.flat,families):
        y=original[k+"_"+measure].to_numpy()
        x=original["as_of"].to_list()
        axis.fill_between(x,0,y,where=y>=0,interpolate=True,color=pos,lw=0)
        axis.fill_between(x,0,y,where=y<=0,interpolate=True,color=neg,lw=0)
        axis.plot(x,y,lw=1.05,color=line)
        axis.axhline(0,color="#647a77" if dark else "#91aaa6",lw=.65)
        axis.spines[:].set_visible(False)
        axis.set_axisbelow(True)
        axis.grid(axis="y",color=grid,lw=.5)
        axis.tick_params(length=0,pad=4,colors=ink,labelsize=9)
        axis.set_title(label,loc="left",fontweight="bold",fontsize=10.5,color=ink,pad=3)
        axis.set_xlim(x[0],x[-1]);axis.set_ylim(lower-span*.055,upper+span*.055)
        if measure=="risk" and lower>=-58 and upper<=85:
            axis.set_yticks([-40,0,40] if lower<-20 else [0,20,40])
        else:
            axis.yaxis.set_major_locator(MaxNLocator(nbins=3))
        axis.yaxis.set_major_formatter(FuncFormatter(lambda v,i:f"{v:g}{suffix}"))
        axis.xaxis.set_major_locator(mdates.YearLocator(5))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    for ax in list(axes.flat)[len(families):]:
        ax.set_visible(False)
    if svg:
        from figure_svg import save_svg
        save_svg(fig,dest,transparent=True)
    else:
        fig.savefig(dest,dpi=165,facecolor="#0d1117" if dark else "white")
        plt.close(fig)


def build(source,destination,labels,measures,half,public):
    df=pl.read_csv(source,try_parse_dates=True,schema_overrides={"arm":pl.String})
    if half:
        new=pl.read_csv(half,try_parse_dates=True,schema_overrides={"arm":pl.String}).filter(pl.col("arm")=="20").with_columns(pl.lit("half").alias("arm"))
        df=pl.concat([df,new.select(df.columns)])
    usual=df.filter(pl.col("arm")=="usual")
    selected=[(k,n) for k,n in labels if k+"_exp" in df.columns]
    for m,(units,tick) in measures.items():
        families=selected if m=="exp" else labels
        if not public:
            draw(usual,families,m,tick,destination/("ridge_family_"+m+".png"),False,False,False)
    if public:
        from figure_svg import svg_path
        dates=usual.sort("as_of")["as_of"].cast(pl.String).to_list()
        config={"kind":"family-history","dates":dates,"families":dict(labels),"measures":{k:v[0] for k,v in measures.items()},"books":{}}
        names={"usual":"Usual shrinkage","20":"20% budget","half":"20%, half charge","25":"25% budget","30":"30% budget"}
        for key,label in names.items():
            book=df.filter(pl.col("arm")==key).sort("as_of")
            if book.is_empty():
                continue
            if book["as_of"].cast(pl.String).to_list()!=dates:raise ValueError("Mismatched calendars")
            config["books"][key]={"label":label,"values":{m:{k:book[k+"_"+m].round(4).to_list() for k,_ in labels if k+"_"+m in book.columns} for m in measures}}
        (destination/"family-history.json").write_text(json.dumps({"version":1,"charts":{"family-history":config}},separators=(",",":"),allow_nan=False)+"\n")
        with plt.rc_context({"svg.hashsalt":"ridge-style-areas","svg.fonttype":"none"}):
            for mobile in (False,True):
                for dark in (False,True):
                    draw(usual,labels,"risk","%",svg_path(destination/"family-history",mobile=mobile,dark=dark),mobile,dark,True)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("monthly",type=Path)
    cli.add_argument("destination",type=Path)
    cli.add_argument("--half",type=Path)
    cli.add_argument("--public",action="store_true")
    args=cli.parse_args()
    build(args.monthly,args.destination,[("momentum","Momentum"),("short_return","Short-term return"),("residual_volatility","Residual volatility"),
        ("size","Size"),("short_interest_ratio","Short interest"),("liquidity","Liquidity"),("beta","Beta style"),("sectors","Sectors combined"),
        ("market","Market"),("remainder","Unexplained / remainder")],{"risk":("Realized risk share (%)","%"),"pnl":("Gross P&L (percentage points)"," pp"),"exp":("Signed exposure (loading)","")},args.half,args.public)
