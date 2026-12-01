#!/usr/bin/env python3
"""Servidor local para Entre cartas. Ollama acessível somente pela máquina."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json, random, time, urllib.request, urllib.error, os
ROOT=os.path.dirname(os.path.abspath(__file__))
MODEL=os.environ.get('OLLAMA_MODEL','qwen3:4b-instruct').strip() or 'qwen3:4b-instruct'
OLLAMA_URL=os.environ.get('OLLAMA_HOST','http://127.0.0.1:11434').rstrip('/')
CARDS=json.load(open(os.path.join(ROOT,'cards.json'),encoding='utf-8'))
GUIDE=open(os.path.join(ROOT,'reading-guide.txt'),encoding='utf-8').read().split('Referências consultadas')[0]
SPREADS={s['id']:s for s in json.load(open(os.path.join(ROOT,'spreads.json'),encoding='utf-8'))}
def ollama(messages,max_tokens=1800):
 body=json.dumps({'model':MODEL,'messages':messages,'stream':False,'options':{'temperature':0.55,'num_predict':max_tokens,'num_ctx':12288}}).encode()
 req=urllib.request.Request(OLLAMA_URL+'/api/chat',data=body,headers={'Content-Type':'application/json'})
 start=time.perf_counter()
 with urllib.request.urlopen(req,timeout=600) as r:data=json.loads(r.read())
 elapsed=round(time.perf_counter()-start,2)
 with open(os.path.join(ROOT,'local-evidence.jsonl'),'a',encoding='utf-8') as log:log.write(json.dumps({'timestamp':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'model':MODEL,'seconds':elapsed,'messages':messages,'response':data},ensure_ascii=False)+'\n')
 return data['message']['content'].replace('/no_think','').strip(),elapsed,data.get('prompt_eval_count'),data.get('eval_count')
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=ROOT,**kw)
 def do_GET(self):
  if self.path=='/api/health':return self.send_json(200,{'ok':True,'model':MODEL})
  if self.path=='/cards.json':return self.send_json(200,CARDS)
  return super().do_GET()
 def do_POST(self):
  try:
   d=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0')))); cards=[next(c for c in CARDS if c['id']==cid) for cid in d.get('cards',[])]
   spread=SPREADS.get(d.get('spread','free'))
   if not spread:return self.send_json(400,{'error':'Modo de tiragem inválido.'})
   positions=spread['positions']
   if len(cards)!=spread['count'] or len(set(c['id'] for c in cards))!=len(cards):return self.send_json(400,{'error':f"Escolha {spread['count']} cartas diferentes para {spread['name']}."})
   if self.path=='/api/reading':
    lines='\n'.join(f"{p}: {c['name']} ({c['meaning']}). Símbolos: {c.get('symbols','Consultar o sentido tradicional, sem inventar detalhes gráficos.')}" for p,c in zip(positions,cards))
    messages=[{'role':'system','content':GUIDE+'\nMÉTODO DESTA TIRAGEM (prevalece sobre qualquer disposição genérica): '+spread['method']+'\n/no_think Você é uma leitora cuidadosa do tarot Rider–Waite–Smith. Faça uma leitura inicial e aberta das cartas seguindo o método selecionado, sem conhecer pergunta ou situação da pessoa. Explique os símbolos e como as cartas formam uma narrativa. Apresente possibilidades para reflexão, sem prever acontecimentos como fatos. Português brasileiro, tom acolhedor, '+spread['words']+' palavras em parágrafos curtos. Interprete cada posição e finalize com uma síntese que conecte as cartas. Termine com um convite curto para a pessoa dizer o que ressoou ou perguntar sobre algum ponto.'},{'role':'user','content':'Modo: '+spread['name']+'. Cartas na ordem de escolha e disposição:\n'+lines+'\n\nFaça a interpretação inicial sem pedir uma pergunta primeiro.'}]
    answer,seconds,prompt_tokens,out_tokens=ollama(messages,spread['tokens'])
    return self.send_json(200,{'cards':cards,'positions':positions,'spread':spread,'reading':answer,'seconds':seconds,'model':MODEL,'prompt_tokens':prompt_tokens,'completion_tokens':out_tokens,'timestamp':time.strftime('%Y-%m-%dT%H:%M:%S%z')})
   if self.path=='/api/followup':
    question=d.get('question','').strip()
    if not question or len(question)>1200:return self.send_json(400,{'error':'Escreva uma pergunta de até 1200 caracteres.'})
    initial=d.get('reading','')[:12000];prev=d.get('history',[])[-8:]
    messages=[{'role':'system','content':GUIDE+'\nMÉTODO DESTA TIRAGEM (prevalece sobre qualquer disposição genérica): '+spread['method']+'\n/no_think Você é uma leitora de tarot simbólica. Responda a pergunta de aprofundamento com base na tiragem e na interpretação inicial fornecida. Não sorteie cartas novas nem faça previsões como fatos. Ajude a pessoa a explorar os símbolos e conectá-los à própria experiência; não dê ordens nem conselhos profissionais. Português brasileiro, 200 a 350 palavras, com conexões concretas às cartas.'},{'role':'user','content':f"Cartas da tiragem: {'; '.join(p+': '+c['name']+' — '+c['meaning'] for p,c in zip(positions,cards))}. Interpretação inicial: {initial}"}]
    for item in prev:
     if item.get('role') in ('user','assistant'):messages.append({'role':item['role'],'content':str(item.get('content',''))[:1500]})
    messages.append({'role':'user','content':question})
    answer,seconds,prompt_tokens,out_tokens=ollama(messages,1300)
    return self.send_json(200,{'answer':answer,'seconds':seconds,'model':MODEL,'prompt_tokens':prompt_tokens,'completion_tokens':out_tokens})
   return self.send_json(404,{'error':'Não encontrado.'})
  except urllib.error.URLError:return self.send_json(503,{'error':f'O Ollama não respondeu. Confirme se está ativo e se {MODEL} está instalado.'})
  except Exception as e:return self.send_json(500,{'error':str(e)})
 def send_json(self,status,obj):
  data=json.dumps(obj,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def log_message(self,fmt,*args):print(self.log_date_time_string(),fmt%args,flush=True)
if __name__=='__main__':
 host=os.environ.get('APP_HOST','127.0.0.1');port=int(os.environ.get('PORT','8765'))
 os.chdir(ROOT);print(f'Entre cartas em http://{host}:{port} — modelo {MODEL} — use Ctrl+C para encerrar',flush=True);ThreadingHTTPServer((host,port),Handler).serve_forever()
