import urllib.request,urllib.parse,json,os,unicodedata,re
majors=[('00 Fool','O Louco','começos, espontaneidade e abertura ao desconhecido'),('01 Magician','O Mago','iniciativa, recursos disponíveis e capacidade de agir'),('02 High Priestess','A Sacerdotisa','intuição, silêncio e conhecimento ainda não revelado'),('03 Empress','A Imperatriz','criatividade, cuidado e crescimento'),('04 Emperor','O Imperador','estrutura, limites e responsabilidade'),('05 Hierophant','O Hierofante','aprendizado, tradição e valores compartilhados'),('06 Lovers','Os Enamorados','escolhas, vínculos e alinhamento de valores'),('07 Chariot','O Carro','direção, determinação e movimento'),('08 Strength','A Força','coragem, paciência e firmeza gentil'),('09 Hermit','O Eremita','introspecção, busca interior e pausa'),('10 Wheel of Fortune','Roda da Fortuna','mudança, ciclos e fatores fora do controle'),('11 Justice','A Justiça','equilíbrio, consequência e decisão ponderada'),('12 Hanged Man','O Enforcado','pausa, perspectiva diferente e espera'),('13 Death','A Morte','fim de ciclo, transformação e espaço para o novo'),('14 Temperance','A Temperança','equilíbrio, paciência e integração gradual'),('15 Devil','O Diabo','apegos, padrões repetidos e limites'),('16 Tower','A Torre','ruptura, revisão de estruturas e mudança inesperada'),('17 Star','A Estrela','esperança, recuperação e confiança gradual'),('18 Moon','A Lua','incerteza, percepção incompleta e imaginação'),('19 Sun','O Sol','clareza, vitalidade e alegria compartilhada'),('20 Judgement','O Julgamento','reavaliação, chamado e aprendizado com o passado'),('21 World','O Mundo','conclusão, integração e próximo ciclo')]
def slug(s):
 s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower();return re.sub(r'[^a-z0-9]+','-',s).strip('-')
os.makedirs('work/tarot-site/cards',exist_ok=True);os.makedirs('outputs/tarot-evidencias/cards',exist_ok=True)
result=[]
for query,name,meaning in majors:
 import time
 time.sleep(1.5)
 url='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode({'action':'query','generator':'search','gsrsearch':'file:RWS Tarot '+query,'gsrnamespace':6,'gsrlimit':1,'prop':'imageinfo','iiprop':'url','iiurlwidth':330,'format':'json'})
 
 try:
  d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'EntreCartas/1.0 (educational project)'}))); p=next(iter(d['query']['pages'].values())); info=p['imageinfo'][0]; img=info.get('thumburl',info['url']).split('?')[0]; req=urllib.request.Request(img,headers={'User-Agent':'EntreCartas/1.0 (educational project)'}); content=urllib.request.urlopen(req).read();fn=slug(name)+'.png'
 except Exception as e:
  print('skip',name,e,flush=True);continue
 for root in ['work/tarot-site/cards','outputs/tarot-evidencias/cards']:open(root+'/'+fn,'wb').write(content)
 result.append({'id':slug(name),'name':name,'meaning':meaning,'image':fn,'source':'https://commons.wikimedia.org/wiki/'+urllib.parse.quote(p['title'].replace(' ','_'))})
 print(name,len(content),flush=True)
open('work/tarot-site/cards.json','w').write(json.dumps(result,ensure_ascii=False,indent=2))
open('outputs/tarot-evidencias/cartas-maiores.json','w').write(json.dumps(result,ensure_ascii=False,indent=2))
