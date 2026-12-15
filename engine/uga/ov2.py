import json,time,urllib.request,urllib.parse,re,os
UA="AfricaPowerWatch/1.0 (https://www.youtube.com/@AfricaPowerWatch)"
Q={'MUR':'Murchison Falls','ALB':'Lake Albert Uganda','HOI':'Hoima','KLA':'Kampala skyline','TAN':'Tanga Tanzania','TUR':'Turkana Kenya','MBS':'Mombasa port','VIC':'Lake Victoria','ELE':'Murchison Falls elephants','PIPE':'oil pipeline construction','TNK':'crude oil tanker ship','DRL':'oil drilling rig','FARM':'Uganda farmer','BOU':'Bank of Uganda','UGX':'Uganda shillings','REF':'oil refinery','PRO':'StopEACOP','NIG':'Niamey Niger'}
def get(u,js=True):
    while True:
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=40).read(); return json.loads(b) if js else b
        except urllib.error.HTTPError as e:
            if e.code==429:
                try: w=int(re.findall(r'(\d+) second',e.read().decode())[0])+5
                except Exception: w=90
                print('wait',w,flush=True); time.sleep(min(w,900)); continue
            print('err',e.code,u[:80],flush=True); return None
        except Exception as e: print('exc',e,flush=True); time.sleep(10)
meta=json.load(open('ovs/meta.json')) if os.path.exists('ovs/meta.json') else {}
for k,q in Q.items():
    if k in meta: continue
    r=get("https://api.openverse.org/v1/images/?"+urllib.parse.urlencode({'q':q,'page_size':20,'license_type':'commercial,modification'}))
    res=[x for x in (r or {}).get('results',[]) if (x.get('width') or 0)>=1200][:8]
    meta[k]=[{'title':x['title'],'creator':x['creator'],'license':x['license'],'ver':x['license_version'],'src':x['source'],'url':x['url'],'page':x['foreign_landing_url'],'w':x.get('width'),'h':x.get('height')} for x in res]
    json.dump(meta,open('ovs/meta.json','w'),indent=1); print(k,len(meta[k]),[m['src'] for m in meta[k]],flush=True); time.sleep(3)
print('OV_DONE')
