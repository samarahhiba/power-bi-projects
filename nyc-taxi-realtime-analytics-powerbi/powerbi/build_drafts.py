"""Generate inspectable TMDL and PBIR *drafts*, not a Desktop-created PBIP."""
import json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
ROOT=Path(__file__).resolve().parent
DRAFT=ROOT/'draft'
FACT='FactTripsLive'; ZONE='DimZone'
SCHEMA='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'
NAVY='#172B43'; YELLOW='#F1C53A'; TEAL='#167D89'; PAPER='#F2F5F8'; GRAY='#5C7084'; WHITE='#FFFFFF'
def uid(k): return str(uuid5(NAMESPACE_URL,'nyc-taxi-local-report/'+k))
def ident(k): return uid(k).replace('-','')[:20]
def dump(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def qname(k): return "'"+k.replace("'","''")+"'" if (' ' in k or '(' in k) else k

# Model source schema: sourceColumn matches sql/init.sql verbatim.
cols={
 FACT: [('event_id','string'),('emitted_at_utc','dateTime'),('received_at_utc','dateTime'),('event_minute_utc','dateTime'),
 ('original_pickup','string'),('source','string'),('pickup_zone_id','int64'),('dropoff_zone_id','int64'),
 ('passenger_count','int64'),('trip_distance','decimal'),('total_amount','decimal'),('is_anomaly','int64'),
 ('anomaly_reason','string'),('last_1m','int64'),('last_5m','int64'),('age_seconds','double'),('ingestion_latency_ms','double')],
 ZONE:[('zone_id','int64'),('zone_name','string'),('borough','string'),('latitude','double'),('longitude','double')]
}
measures={
 'Trips (60m)':('COUNTROWS(FactTripsLive)','#,##0','Number of deduplicated records received in the previous 60 minutes; subject to report filters.'),
 'Trips (1m)':('COALESCE(SUM(FactTripsLive[last_1m]), 0)','#,##0','Trips received during the previous 60 seconds.'),
 'Trips (5m)':('COALESCE(SUM(FactTripsLive[last_5m]), 0)','#,##0','Trips received during the previous five minutes.'),
 'Revenue (5m)':('COALESCE(CALCULATE(SUM(FactTripsLive[total_amount]), FactTripsLive[last_5m] = 1), 0)','$#,##0.00','Recorded nonnegative total trip charges received in five minutes; not net taxi operator revenue.'),
 'Average Distance (mi)':('AVERAGE(FactTripsLive[trip_distance])','0.00','Average recorded trip distance, miles.'),
 'Average Fare':('AVERAGE(FactTripsLive[total_amount])','$#,##0.00','Average recorded trip total, USD.'),
 'Alerts (5m)':('COALESCE(CALCULATE(SUM(FactTripsLive[is_anomaly]), FactTripsLive[last_5m] = 1), 0)','#,##0','Trip rule flags in the previous five minutes; not confirmed fraud.'),
 'Alerts (60m)':('SUM(FactTripsLive[is_anomaly])','#,##0','Number of flagged trips within the rolling hour.'),
 'Alert Rate (60m)':('DIVIDE(SUM(FactTripsLive[is_anomaly]), [Trips (60m)])','0.0%','Flagged trips divided by included trips over sixty minutes. Blank for no trips.'),
 'Seconds Since Latest Event':('MIN(FactTripsLive[age_seconds])','0.0','Seconds since most recent database receipt, or blank when there is no event in the window.'),
 'Average Ingestion Latency (ms)':('AVERAGE(FactTripsLive[ingestion_latency_ms])','0.0','Mean receipt time minus emission time, milliseconds; not report display latency.'),
}
def tmdl_table(table,source):
    lines=[f'table {table}',f'\tlineageTag: {uid(table)}']
    if table==FACT:
        for name,(dax,fmt,desc) in measures.items():
            lines+=['',f'\t/// {desc}',f'\tmeasure {qname(name)} = {dax}',f'\t\tformatString: {fmt}',f'\t\tlineageTag: {uid(table+name)}']
    for name,typ in cols[table]:
        lines+=['',f'\tcolumn {name}',f'\t\tdataType: {typ}',f'\t\tlineageTag: {uid(table+name)}',f'\t\tsummarizeBy: none',f'\t\tsourceColumn: {name}']
        if typ=='dateTime': lines+=['\t\tformatString: yyyy-MM-dd HH:mm:ss']
        elif name=='total_amount': lines+=['\t\tformatString: $#,##0.00']
        elif name in ('trip_distance','age_seconds','ingestion_latency_ms'): lines+=['\t\tformatString: 0.00']
        if name in ('latitude','longitude'):lines+=[f'\t\tdataCategory: {name.capitalize()}']
        if (table==ZONE and name=='zone_id') or (table==FACT and name=='event_id'):lines+=['\t\tisKey']
        if name in ['last_1m','last_5m','is_anomaly','age_seconds','ingestion_latency_ms']:
            lines+=['\t\tisHidden']
    lines+=['',f'\tpartition {table} = m','\t\tmode: directQuery','\t\tsource =','\t\t\tlet',
             '            \tSource = PostgreSQL.Database("localhost:5432", "taxi"),'.replace('            \t','\t\t\t\t'),
             f'\t\t\t\tNavigation = Source{{[Schema="public", Item="{source}"]}}[Data]',
             '\t\t\tin','\t\t\t\tNavigation','',
             '\tannotation PBI_ResultType = Table']
    return '\n'.join(lines)+'\n'
for table,source in [(FACT,'fact_trips_live'),(ZONE,'dim_zone')]:
    (DRAFT/'model'/'tables'/f'{table}.tmdl').write_text(tmdl_table(table,source),encoding='utf-8')
(DRAFT/'model'/'relationships.tmdl').write_text(f'relationship {uid("pickup relationship")}\n\tfromColumn: {FACT}.pickup_zone_id\n\ttoColumn: {ZONE}.zone_id\n',encoding='utf-8')
(ROOT/'measures.dax').write_text('// Rolling windows use PostgreSQL receipt time (UTC).\n'+'\n'.join(f'{k} = {v[0]}' for k,v in measures.items())+'\n',encoding='utf-8')

# PBIR drafts. Native visuals only; all data fields bind to the semantic model above.
def expr(v):
    val = ('true' if v else 'false') if isinstance(v,bool) else str(v)+'D' if isinstance(v,(int,float)) else "'"+v.replace("'","''")+"'"
    return {'expr':{'Literal':{'Value':val}}}
def color(v):return {'solid':{'color':expr(v)}}
def obj(**kwargs):return [{'properties':kwargs}]
def field(table,name,measure=False,alias=None):
    return {('Measure' if measure else 'Column'):{'Expression':{'SourceRef':{'Source' if alias else 'Entity':alias or table}},'Property':name}}
def projection(t,n,measure=False,label=None):
    return {'field':field(t,n,measure),'queryRef':f'{t}.{n}','nativeQueryRef':label or n}
def m(n,label=None):return projection(FACT,n,True,label)
def c(n,t=FACT,label=None):return projection(t,n,False,label)
def condition_filter(t,n,cond):
    return {'Version':2,'From':[{'Name':'f','Entity':t,'Type':0}],'Where':[{'Condition':cond}]}
def in_filter(t,n,values):
    return condition_filter(t,n,{'In':{'Expressions':[field(t,n,alias='f')],'Values':[[{'Literal':{'Value':v}}] for v in values]}})
def cat_filter(t,n,values):
    return {'name':ident('filter-'+n),'field':field(t,n),'type':'Categorical','filter':in_filter(t,n,values),'howCreated':'User'}
def greater_than(t,n,number):
    return {'name':ident('filter-gt-'+n),'field':field(t,n),'type':'Advanced','filter':condition_filter(t,n,{'Comparison':{'ComparisonKind':1,'Left':field(t,n,alias='f'),'Right':{'Literal':{'Value':f'{number}L'}}}}),'howCreated':'User'}
def topn(t,n,measure_name,nmax):
    return {'name':ident('top-'+n),'field':field(t,n),'type':'TopN','filter':condition_filter(t,n,{'VisualTopN':{'Expression':field(t,n,alias='f'),'Count':{'Literal':{'Value':f'{nmax}L'}},'OrderBy':field(FACT,measure_name,True),'IsAscending':False}}),'howCreated':'User'}
def container(title=None,background=WHITE):
    result={'background':obj(show=expr(True),color=color(background),transparency=expr(0))}
    if title:result['title']=obj(show=expr(True),text=expr(title),fontColor=color(NAVY),fontSize=expr(12),fontFamily=expr('Segoe UI Semibold'))
    return result
def page(pid,display):
    name=ident(pid)
    p={'$schema':SCHEMA+'page/2.0.0/schema.json','name':name,'displayName':display,'displayOption':'FitToPage','width':1440,'height':810,'objects':{'background':obj(color=color(PAPER),transparency=expr(0))}}
    return p
def visual(p,k,typ,x,y,w,h,roles=None,title=None,sort=None,objects=None,filters=None,bg=WHITE):
    name=ident(p['name']+k); pos={'x':x,'y':y,'z':1000,'width':w,'height':h,'tabOrder':y*1440+x}
    v={'$schema':SCHEMA+'visualContainer/2.7.0/schema.json','name':name,'position':pos,'visual':{'visualType':typ,'visualContainerObjects':container(title,bg),'drillFilterOtherVisuals':True}}
    if roles:
        v['visual']['query']={'queryState':{k:{'projections':v} for k,v in roles.items()}}
        if sort:
            v['visual']['query']['sortDefinition']={'sort':[{'field':sort[0]['field'],'direction':sort[1]}],'isDefaultSort':True}
    if objects:v['visual']['objects']=objects
    if filters:v['filterConfig']={'filters':filters}
    dump(DRAFT/'report'/'pages'/p['name']/'visuals'/name/'visual.json',v)
    return v
def header(p,title,subtitle):
    # Textbox with rich text rather than an image: editable at every scale.
    paragraphs=[{'textRuns':[{'value':title,'textStyle':{'fontFamily':'Segoe UI Semibold','fontSize':'26pt','color':WHITE}}]},
                {'textRuns':[{'value':subtitle,'textStyle':{'fontFamily':'Segoe UI','fontSize':'12pt','color':'#DCE6F0'}}]}]
    return visual(p,'header','textbox',24,20,1040,84,objects={'general':obj(paragraphs=paragraphs)},bg=NAVY)
def slicer(p):
    v=visual(p,'source','slicer',1080,20,336,84,{'Values':[c('source',label='Event source')]},'Event source · select one',
          objects={'data':obj(mode=expr('Dropdown')),'selection':obj(singleSelect=expr(True),selectAllCheckboxEnabled=expr(False)),
                   'general':obj(filter={'filter':in_filter(FACT,'source',["'demo'"])})})
    v['visual']['syncGroup']={'groupName':'EventSource','fieldChanges':True,'filterChanges':True}
    dump(DRAFT/'report'/'pages'/p['name']/'visuals'/v['name']/'visual.json',v)
def card(p,name,title,x,accent=NAVY):
    return visual(p,name,'card',x,120,336,118,{'Values':[m(name)]},title,
                  objects={'labels':obj(color=color(accent),fontSize=expr(30),labelDisplayUnits=expr(0)),
                           'categoryLabels':obj(show=expr(False))})
def footer(p,text):
    paragraphs=[{'textRuns':[{'value':text,'textStyle':{'fontFamily':'Segoe UI','fontSize':'11pt','color':GRAY}}]}]
    return visual(p,'footer','textbox',24,776,1392,25,objects={'general':obj(paragraphs=paragraphs)},bg=PAPER)
def complete(p,notify_cards,charts):
    # Click-to-highlight between charts remains enabled; KPI cards and source
    # selector stay at page-wide scope, avoiding misleading freshness when drilling.
    p['visualInteractions']=[{'source':a['name'],'target':b['name'],'type':'NoFilter'} for a in charts for b in notify_cards]
    dump(DRAFT/'report'/'pages'/p['name']/'page.json',p)

p1=page('live','Live Operations')
header(p1,'NYC TAXI  |  LIVE OPERATIONS','Rolling receipt-time analytics · UTC · Demo / historical replay (not live fleet GPS)')
slicer(p1)
cards1=[card(p1,'Trips (1m)','Trips · last minute',24,TEAL),card(p1,'Revenue (5m)','Recorded charges · last 5m',376),
        card(p1,'Alerts (5m)','Rule flags · last 5m',728,'#BA533F'),card(p1,'Seconds Since Latest Event','Freshness · seconds',1080)]
charts1=[]
charts1.append(visual(p1,'volume','lineChart',24,254,844,248,{'Category':[c('event_minute_utc',label='Receipt minute (UTC)')],'Y':[m('Trips (60m)','Trips')]},'Trip arrivals per minute · rolling 60m',sort=(c('event_minute_utc'),'Ascending')))
charts1.append(visual(p1,'distance','clusteredColumnChart',884,254,532,248,{'Category':[c('passenger_count',label='Passengers')],'Y':[m('Average Distance (mi)')]},'Average distance by party size',sort=(c('passenger_count'),'Ascending'),filters=[greater_than(FACT,'passenger_count',0)]))
charts1.append(visual(p1,'pickup','clusteredBarChart',24,518,844,242,{'Category':[c('zone_name',ZONE,'Pickup zone')],'Y':[m('Trips (60m)','Trips')]},'Top 8 pickup zones · rolling 60m',sort=(m('Trips (60m)'),'Descending'),filters=[topn(ZONE,'zone_name','Trips (60m)',8)]))
charts1.append(visual(p1,'borough','donutChart',884,518,532,242,{'Category':[c('borough',ZONE,'Pickup borough')],'Y':[m('Trips (60m)','Trips')]},'Trip share by pickup borough'))
footer(p1,'Charges are recorded trip totals, not profit. Source: demo = synthetic; tlc_replay = historical. Boundary minutes may be partial.')
complete(p1,cards1,charts1)

p2=page('quality','Quality & Alerts')
header(p2,'NYC TAXI  |  QUALITY & ALERTS','Monitor ingestion health and rule-flagged records · rolling 60m · UTC')
slicer(p2)
cards2=[card(p2,'Alert Rate (60m)','Alert rate · rolling hour',24,'#BA533F'),
        card(p2,'Average Ingestion Latency (ms)','Mean ingestion latency · ms',376,TEAL),
        card(p2,'Alerts (5m)','Rule flags · last 5m',728,'#BA533F'),
        card(p2,'Seconds Since Latest Event','Freshness · seconds',1080)]
charts2=[]
charts2.append(visual(p2,'alerttrend','lineChart',24,254,844,204,{'Category':[c('event_minute_utc',label='Receipt minute (UTC)')],'Y':[m('Alerts (60m)','Alerts')]},'Rule flags per minute',sort=(c('event_minute_utc'),'Ascending')))
charts2.append(visual(p2,'reasons','clusteredBarChart',884,254,532,204,{'Category':[c('anomaly_reason',label='Rule')],'Y':[m('Alerts (60m)','Alerts')]},'Flag reasons · rolling 60m',sort=(m('Alerts (60m)'),'Descending'),filters=[cat_filter(FACT,'is_anomaly',['1L'])]))
charts2.append(visual(p2,'alerttable','tableEx',24,474,1392,286,{'Values':[c('received_at_utc',label='Receipt (UTC)'),c('pickup_zone_id',label='Pickup zone ID'),c('trip_distance',label='Miles'),c('total_amount',label='Recorded total'),c('anomaly_reason',label='Rule flag'),c('event_id',label='Event ID')]},'Flagged trips · newest first',sort=(c('received_at_utc'),'Descending'),filters=[cat_filter(FACT,'is_anomaly',['1L'])]))
footer(p2,'Flags are heuristic outliers and not confirmed fraud. Ingestion latency is not end-to-end report refresh latency.')
complete(p2,cards2,charts2)
dump(DRAFT/'report'/'pages'/'pages.json',{'$schema':SCHEMA+'pagesMetadata/1.0.0/schema.json','pageOrder':[p1['name'],p2['name']],'activePageName':p1['name']})
dump(ROOT/'taxi-theme.json',{'name':'NYC Taxi | Operations','dataColors':[TEAL,YELLOW,'#4B7BEC','#E06A59','#90AF8B','#AF8DE3'],'background':PAPER,'foreground':NAVY,'tableAccent':TEAL})
print('Wrote draft model, measures, theme and two PBIR pages.')
