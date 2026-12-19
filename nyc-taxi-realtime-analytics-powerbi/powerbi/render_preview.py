"""Render illustrative report layouts from deterministic synthetic demo rows.
Not a Desktop export; simulated receipt timestamps and ingestion latency.
Optional preview dependencies: matplotlib.
"""
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean
import sys
import random
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from stream import demo_rows, anomaly
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'previews'; OUT.mkdir(exist_ok=True)
NAVY='#172B43'; PAPER='#F2F5F8'; TEAL='#167D89'; YELLOW='#F1C53A'; WARN='#BA533F'; GRAY='#5C7084'
plt.rcParams.update({'text.parse_math':False,'font.family':'DejaVu Sans','font.size':10,'text.color':NAVY,'axes.labelcolor':GRAY,'xtick.color':GRAY,'ytick.color':GRAY})
zones={132:'JFK Airport',138:'LaGuardia Airport',161:'Midtown Center',230:'Times Sq / Theater District',237:'Upper East Side South',186:'Penn Station / Madison Sq West',79:'East Village',43:'Central Park'}
rng=random.Random(17); sample=[]; now=datetime(2026,12,18,19,30,30,tzinfo=timezone.utc)
gen=demo_rows()
for n in range(60*60*10):
    t=now-timedelta(seconds=(60*60*10-n)/10)
    row=next(gen); row['t']=t;row['flag']=anomaly(row['trip_distance'],row['total_amount']);row['latency']=rng.uniform(8,45);sample.append(row)
last1=[e for e in sample if (now-e['t']).total_seconds()<=60]
last5=[e for e in sample if (now-e['t']).total_seconds()<=300]
alerts=[e for e in sample if e['flag']]
minutes=Counter(e['t'].replace(second=0,microsecond=0) for e in sample)
flag_minutes=Counter(e['t'].replace(second=0,microsecond=0) for e in alerts)
dist=defaultdict(list)
for e in sample: dist[e['passenger_count']].append(e['trip_distance'])
zonecount=Counter(e['PULocationID'] for e in sample)
borough=Counter('Queens' if e['PULocationID'] in (132,138) else 'Manhattan' for e in sample)
reason=Counter(e['flag'] for e in alerts)
def layout(title,subtitle,cards):
    fig=plt.figure(figsize=(14.4,8.1),dpi=120,facecolor=PAPER)
    def block(x,y,w,h,face='#FFFFFF'):
        ax=fig.add_axes([x/1440,(810-y-h)/810,w/1440,h/810],facecolor=face)
        for s in ax.spines.values():s.set_visible(False)
        ax.set_xticks([]);ax.set_yticks([])
        return ax
    h=block(24,20,1040,84,NAVY);h.text(.025,.65,title,color='white',fontsize=22,fontweight='bold',va='center');h.text(.025,.26,subtitle,color='#DCE6F0',fontsize=10,va='center')
    h=block(1080,20,336,84);h.text(.05,.76,'EVENT SOURCE',fontsize=9,color=GRAY,fontweight='bold');h.text(.05,.24,'demo   ▾',fontsize=15,weight='bold')
    for i,(label,value,accent) in enumerate(cards):
        a=block(24+352*i,120,336,118);a.text(.06,.77,label,color=GRAY,fontsize=11,weight='medium');a.text(.06,.27,value,color=accent,fontsize=27,weight='bold')
    return fig,block
def chart(fig,block,x,y,w,h,title):
    bg=block(x,y,w,h);bg.text(.025,.94,title,va='top',fontsize=12,weight='bold')
    ax=fig.add_axes([(x+52)/1440,(810-y-h+32)/810,(w-75)/1440,(h-68)/810])
    for s in ax.spines.values():s.set_visible(False)
    ax.grid(axis='y',alpha=.16);ax.tick_params(axis='both',length=0,labelsize=8)
    return ax
def footer(fig,txt):
    fig.text(.019,.012,txt,fontsize=9,color=GRAY)
def timechart(ax,counts):
    x=sorted(minutes);ax.plot(range(len(x)),[counts[d] for d in x],color=TEAL,lw=2)
    ax.fill_between(range(len(x)),[counts[d] for d in x],color=TEAL,alpha=.10)
    xt=range(0,len(x),10);ax.set_xticks(list(xt),[x[i].strftime('%H:%M') for i in xt]);ax.set_ylim(bottom=0);ax.yaxis.set_major_locator(MaxNLocator(4))
fig,b=layout('NYC TAXI  |  LIVE OPERATIONS','Rolling receipt-time analytics · UTC · Synthetic design preview (not a Desktop export)',[
('Trips · last minute',f'{len(last1):,}',TEAL),('Recorded charges · last 5m',f'${sum(e["total_amount"] for e in last5):,.0f}',NAVY),
('Rule flags · last 5m',f'{sum(bool(e["flag"]) for e in last5):,}',WARN),('Freshness · seconds','0.1',NAVY)])
timechart(chart(fig,b,24,254,844,248,'Trip arrivals per minute · rolling 60m'),minutes)
a=chart(fig,b,884,254,532,248,'Average distance by party size');x=sorted(dist);a.bar(x,[mean(dist[k]) for k in x],color=TEAL,width=.64);a.set_xticks(x);a.set_ylabel('Miles');a.yaxis.set_major_locator(MaxNLocator(4))
a=b(24,518,844,242);a.text(.025,.94,'Top 8 pickup zones · rolling 60m',va='top',fontsize=12,weight='bold')
a=fig.add_axes([.185,.088,.40,.222]);d=zonecount.most_common();a.barh(range(8),[v for _,v in d],color=TEAL,height=.56);a.set_yticks(range(8),[zones[k] for k,_ in d],fontsize=8);a.invert_yaxis();a.tick_params(length=0,labelsize=8);[s.set_visible(False) for s in a.spines.values()];a.grid(axis='x',alpha=.15)
a=b(884,518,532,242);a.text(.04,.94,'Trip share by pickup borough',va='top',fontsize=12,weight='bold');ax=fig.add_axes([.64,.084,.18,.24]);ax.pie(list(borough.values()),colors=[TEAL,YELLOW],wedgeprops={'width':.35,'edgecolor':'white'},startangle=90,autopct='%1.0f%%',pctdistance=.78,textprops={'fontsize':9});a.text(.62,.48,'●  Manhattan',color=TEAL,fontsize=10);a.text(.62,.34,'●  Queens',color='#A27B00',fontsize=10)
footer(fig,'DESIGN PREVIEW · Synthetic fixed-rate data and illustrative receipt times. Actual dashboard values require the local stream.')
fig.savefig(OUT/'live-operations-preview.png',dpi=120);plt.close(fig)
fig,b=layout('NYC TAXI  |  QUALITY & ALERTS','Rule-flagged records and ingestion health · Synthetic design preview (not a Desktop export)',[
('Alert rate · rolling hour',f'{100*len(alerts)/len(sample):.1f}%',WARN),('Mean ingestion latency · ms',f'{mean(e["latency"] for e in sample):.1f}',TEAL),
('Rule flags · last 5m',f'{sum(bool(e["flag"]) for e in last5):,}',WARN),('Freshness · seconds','0.1',NAVY)])
timechart(chart(fig,b,24,254,844,204,'Rule flags per minute'),flag_minutes)
a=b(884,254,532,204);a.text(.04,.92,'Flag reasons · rolling 60m',va='top',fontsize=12,weight='bold')
ax=fig.add_axes([.79,.493,.18,.14]);data=reason.most_common();ax.barh(range(len(data)),[v for _,v in data],color=WARN,height=.55);ax.set_yticks(range(len(data)),[k for k,_ in data],fontsize=8);ax.invert_yaxis();ax.tick_params(length=0,labelsize=8);[s.set_visible(False) for s in ax.spines.values()]
a=b(24,474,1392,286);a.text(.015,.93,'Flagged trips · newest first',fontsize=12,weight='bold',va='top')
cols=['Receipt (UTC)','Pickup zone ID','Miles','Recorded total','Rule flag']
rows=[[e['t'].strftime('%Y-%m-%d %H:%M:%S'),str(e['PULocationID']),f'{e["trip_distance"]:.2f}',f'${e["total_amount"]:.2f}',e['flag']] for e in alerts[-7:][::-1]]
table=a.table(cellText=rows,colLabels=cols,cellLoc='left',colLoc='left',bbox=[.015,.05,.97,.79],colWidths=[.24,.15,.10,.15,.36]);table.auto_set_font_size(False);table.set_fontsize(9)
for (i,j),cell in table.get_celld().items():
    cell.set_edgecolor('#E0E7ED');cell.set_facecolor(NAVY if i==0 else ('#F1F5F8' if i%2==0 else '#FFFFFF'));cell.set_text_props(color='white' if i==0 else NAVY,weight='bold' if i==0 else 'normal')
footer(fig,'DESIGN PREVIEW · Latency values are simulated for illustration. Rule flags are not confirmed fraud.')
fig.savefig(OUT/'quality-alerts-preview.png',dpi=120);plt.close(fig)
