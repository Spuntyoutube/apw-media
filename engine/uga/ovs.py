import json,time,urllib.request,urllib.parse,os,sys
UA="AfricaPowerWatch/1.0 (https://www.youtube.com/@AfricaPowerWatch)"
Q={'PLT':'platinum mine South Africa','SME':'smelter South Africa','LNG':'LNG tanker','WH':'White House Washington','CHR':'chromite','PAR':'Parliament Cape Town','LON':'Marikana mine','DUR':'Durban port containers','FRU':'Western Cape fruit farm','JHB':'Johannesburg skyline','MNG':'manganese ore','DOR':'Doral golf resort Miami','RBC':'Richards Bay','PTN':'platinum nugget','BIC':'Bushveld'}
def get(u):
  for i in range(6):
    try:
      return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=30).read()
    except Exception as e:
      print('retry',u[:80],e); time.sleep(8)
meta={}
for k,q in Q.items():
  u="https://api.openverse.org/v1/images/?"+urllib.parse.urlencode({'q':q,'page_size':12,'license_type':'commercial,modification','source':'flickr'})
  r=json.loads(get(u)); res=[x for x in r['results'] if (x.get('width') or 2000)>=1000][:5]
  meta[k]=[]
  for n,x in enumerate(res):
    f=f'ovs/{k}_{n}.jpg'; b=get(x['url'])
    if b: open(f,'wb').write(b); meta[k].append({'f':f,'title':x['title'],'creator':x['creator'],'license':x['license'],'ver':x['license_version'],'page':x['foreign_landing_url']})
  print(k,len(meta[k]),flush=True); time.sleep(4)
json.dump(meta,open('ovs/meta.json','w'),indent=1)
