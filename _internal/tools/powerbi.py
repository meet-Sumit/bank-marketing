"""Generate the editable PBIP project with a portable embedded source snapshot."""
from pathlib import Path
import json, base64, zlib, textwrap
import pandas as pd
from jsonschema import Draft7Validator
from referencing import Registry, Resource

root=Path("powerbi")
old=Path("_internal/previous/powerbi")
schemas=[json.loads(p.read_text()) for p in Path("_internal/tools/schemas").glob("*.json")]
registry=Registry().with_resources((s["$id"],Resource.from_contents(s)) for s in schemas)
registry=registry.with_resources((s["$id"].replace("schema.embedded","schema-embedded"),Resource.from_contents(s)) for s in schemas)
def save(path,obj,schema=None):
    if schema:
        spec=next(s for s in schemas if s["$id"].endswith("/"+schema+"/schema.json"))
        obj={"$schema":spec["$id"],**obj}
        Draft7Validator(spec,registry=registry).validate(obj)
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,indent=2),encoding='utf8')
    tmp.replace(path)
name='Bank_Marketing_Dashboard'
report=root/'Campaign.Report'
model=root/'Campaign.SemanticModel'
save(root/(name+'.pbip'),dict(version="1.0",artifacts=[dict(report=dict(path=report.name))],
                              settings=dict(enableAutoRecovery=True)),'pbipProperties/1.0.0')
save(report/'definition.pbir',dict(version="4.0",datasetReference=dict(byPath=dict(path='../'+model.name))),'definitionProperties/2.0.0')
save(model/'definition.pbism',dict(version="1.0",settings={}),"definitionProperties/1.0.0")
source=Path('data/bank_cleaned.csv')
blob=source.read_bytes()
chunks=textwrap.wrap(base64.b64encode(zlib.compress(blob)[2:-4]).decode(),24000)
encoded="Text.Combine({"+",".join(json.dumps(c) for c in chunks)+"})"
m=(old/'power_query/Campaign.m').read_text().replace('File.Contents(CsvPath)',
    'Binary.Decompress(Binary.FromText('+encoded+', BinaryEncoding.Base64), Compression.Deflate)')
df=pd.read_csv(source)
columns=[]
for col in df:
    c=dict(name=col,dataType='int64' if df[col].dtype.kind=='i' else 'string',sourceColumn=col,summarizeBy='none')
    if col=='month': c['sortByColumn']='month_num'
    columns.append(c)
dax=(old/'dax/measures.dax').read_text().strip()
dax += """

Opportunity cost = 25 * [Exposed wins]

Scenario net = 0.5 * [Excess] - [Opportunity cost]

Break even = DIVIDE(2 * [Excess], [Exposed wins])"""
measures=[]
for block in dax.split('\n\n'):
    key,exp=block.split(' = ',1)
    fmt='0.00%' if key.lower().endswith(('response','share')) else '0.00' if key in ('Intensity','Attempts per win') else '#,0'
    if key in ("Records","Attempts","Subscriptions","Excess","Affected","Exposed wins"):
        exp="COALESCE(("+exp+"), 0)"
    if key in ("Scenario net","Break even"):
        fmt="#,0.00"
    measures.append(dict(name=key,expression=exp,formatString=fmt))
def table(n,cols,expr,measures):
    return dict(name=n,columns=cols,measures=measures,partitions=[
        dict(name=n,mode='import',source=dict(type='m',expression=expr.splitlines()))])
tables=[table('Campaign',columns,m,measures),
    table('Limits',[dict(name="Value",sourceColumn="Value",dataType='int64',summarizeBy='none')],
          'Table.TransformColumnTypes(Table.FromList({3..7}, Splitter.SplitByNothing(), {"Value"}), {{"Value", Int64.Type}})',[])]
save(model/'model.bim',dict(name="Campaign",compatibilityLevel=1567,model=dict(
    culture="en-US",defaultPowerBIDataSourceVersion="powerBI_V3",sourceQueryCulture="en-US",tables=tables)))
base=report/'definition'
save(base/'version.json',dict(version='2.0.0'),'versionMetadata/1.0.0')
save(base/'report.json',dict(themeCollection=dict(baseTheme=dict(name="CY24SU06",reportVersionAtImport="5.55",type="SharedResources"))),'report/2.0.0')
pages=[
('Executive Overview','contact',['Records','Attempts','Subscriptions','Response'],'frequency','Attempts','frequency','Response','history','Compare workload with response. Observations can include multiple calls.'),
('Customer Segmentation','education',['Records','Subscriptions','Response','Intensity'],'job','Subscriptions','age_group','Records','balance_group','Compare group sizes before rates. Do not exclude people based on demographics.'),
('Campaign Performance','history',['Records','Unsuccessful','Response','Attempts per win'],'month','Records','contact','Response','month','Months pool years. Channel refers only to the last call.'),
('Contact Efficiency','Value',['Limit chosen','Excess','Exposed wins','Excess share'],'frequency','Attempts','contact','Excess','frequency','Select a single limit. Five applies when no single value is selected.'),
('Scenario Economics','prior',['Limit chosen','Opportunity cost','Scenario net','Break even'],'Value','Scenario net','Value','Break even','Value','Call-cost units | 50% avoided, 25% lost, value 100. Cards use cap 5 unless one cap is selected.')]
ids=[f'{i:020x}' for i in range(1,6)]
save(base/'pages/pages.json',dict(pageOrder=ids,activePageName=ids[0]),'pagesMetadata/1.0.0')
def role(k):
    entity='Limits' if k=='Value' else 'Campaign'
    column=k in df or k=='Value'
    field={('Column' if column else 'Measure'):dict(Expression=dict(SourceRef=dict(Entity=entity)),Property=k)}
    assert column or k in [m['name'] for m in measures]
    return dict(field=field,queryRef=entity+'.'+k,nativeQueryRef=k)
def literal(v):
    return dict(expr=dict(Literal=dict(Value=v)))
for i,(title,slicer,cards,x1,y1,x2,y2,group,caption) in enumerate(pages):
    folder=base/'pages'/ids[i]
    save(folder/'page.json',dict(name=ids[i],displayName=title,displayOption='FitToPage',width=1280,height=720),'page/2.0.0')
    def visual(j,kind,fields,x,y,w,h,title):
        uid=f'{(i+1)*100+j:020x}'
        query={key:dict(projections=[role(k) for k in values]) for key,values in fields.items()}
        objects=dict(title=[dict(properties=dict(show=literal("true"),text=literal("'"+title+"'"),fontSize=literal('12D'),bold=literal('true')))])
        v=dict(visualType=kind,query=dict(queryState=query),visualContainerObjects=objects)
        save(folder/'visuals'/uid/'visual.json',dict(name=uid,position=dict(x=x,y=y,z=j,width=w,height=h,tabOrder=j),visual=v),'visualContainer/2.1.0')
    visual(1,'slicer',{'Values':[slicer]},16,14,174,162,'Limit' if slicer=='Value' else slicer.title())
    for j,key in enumerate(cards):
        visual(j+2,'card',{'Values':[key]},204+268*j,14,256,162,key)
    for j,(x,y) in enumerate([(x1,y1),(x2,y2)]):
        visual(j+6,'clusteredColumnChart',{'Category':[x],'Y':[y]},16+630*j,198,610,263,y+' by '+('limit' if x=='Value' else x.replace('_',' ')))
    values=['Affected','Exposed wins','Excess','Excess share','Affected response'] if i>=3 else ['Records','Subscriptions','Response','Attempts']
    if i==4:
        values=["Excess","Exposed wins","Opportunity cost","Scenario net","Break even"]
    visual(8,'tableEx',{'Values':[group]+values},16,475,1244,235,caption)
print('5 pages, 40 containers, 17 measures. All report JSON schema checks passed.')
