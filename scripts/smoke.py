#!/usr/bin/env python3
"""Smoke-test Compose examples using isolated projects, random loopback ports and disposable data."""
from __future__ import annotations
import argparse, datetime, hashlib, hmac, json, os, re, shutil, socket, struct, subprocess, tempfile, time, uuid
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
PORT = re.compile(r'\$\{([A-Z][A-Z0-9_]*_PORT):-\d+\}')
VAR = re.compile(r'\$\{([A-Z][A-Z0-9_]*)[:?}]')

def run(args, *, cwd, env, timeout=120, input_text=None):
    return subprocess.run(args, cwd=cwd, env=env, input=input_text, text=True,
                          capture_output=True, timeout=timeout, check=True)

def failure(exc: Exception) -> str:
    # Rendered Compose output, logs and exception messages may contain credentials.
    if isinstance(exc, subprocess.CalledProcessError):
        return f"exit {exc.returncode}"
    return type(exc).__name__

def copy_template(source: Path, dest: Path) -> None:
    # Never copy private .env files, local data or model caches into the build context.
    files = ['docker-compose.yml', '.env.example', 'Dockerfile', '.dockerignore', 'requirements.txt']
    files.extend(str(p.relative_to(source)) for p in (source / 'patches').glob('*.py'))
    for name in files:
        path = source / name
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError('Expected regular template files')
        if path.is_file():
            (dest / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest / name)

def http(port, path='/', *, data=None, headers=None, method=None):
    with urlopen(Request(f'http://127.0.0.1:{port}{path}', data=data, headers=headers or {}, method=method), timeout=10) as r:
        return r.read().decode('utf-8', errors='replace'), dict(r.headers)

def retry(fn, seconds=90):
    end=time.monotonic()+seconds; last=None
    while time.monotonic()<end:
        try: return fn()
        except Exception as exc: last=exc;time.sleep(2)
    raise TimeoutError('Probe timed out') from last

def free_port(used):
    while True:
        with socket.socket() as s:
            s.bind(('127.0.0.1',0));p=s.getsockname()[1]
        if p not in used:used.add(p);return p

def dynamodb_list(port):
    # DynamoDB Local accepts arbitrary fake test credentials; no cloud account is contacted.
    body=b'{}'; now=datetime.datetime.now(datetime.timezone.utc);date=now.strftime('%Y%m%d');stamp=now.strftime('%Y%m%dT%H%M%SZ')
    host=f'127.0.0.1:{port}';target='DynamoDB_20120810.ListTables'
    headers={'content-type':'application/x-amz-json-1.0','host':host,'x-amz-date':stamp,'x-amz-target':target}
    signed=';'.join(headers);canonical='POST\n/\n\n'+''.join(f'{k}:{v}\n' for k,v in headers.items())+'\n'+signed+'\n'+hashlib.sha256(body).hexdigest()
    scope=f'{date}/us-east-1/dynamodb/aws4_request'
    def hm(k,v):return hmac.new(k,v.encode(),hashlib.sha256).digest()
    key=hm(hm(hm(hm(b'AWS4local-secret',date),'us-east-1'),'dynamodb'),'aws4_request')
    sig=hm(key,'AWS4-HMAC-SHA256\n'+stamp+'\n'+scope+'\n'+hashlib.sha256(canonical.encode()).hexdigest()).hex()
    headers['Authorization']=f'AWS4-HMAC-SHA256 Credential=local/{scope}, SignedHeaders={signed}, Signature={sig}'
    assert 'TableNames' in json.loads(http(port,data=body,headers=headers)[0])

def kafka_host_metadata(port):
    # Read metadata from a localhost broker and check the advertised external listener.
    client=b'compose-smoke';payload=struct.pack('>hhih',3,0,7,len(client))+client+struct.pack('>i',0)
    with socket.create_connection(('127.0.0.1',port),timeout=10) as s:
        s.sendall(struct.pack('>i',len(payload))+payload)
        def take(n):
            out=b''
            while len(out)<n:
                data=s.recv(n-len(out))
                if not data:raise OSError('short Kafka response')
                out+=data
            return out
        n=struct.unpack('>i',take(4))[0];assert 0<n<1024*1024
        msg=take(n); corr,count=struct.unpack_from('>ii',msg,0);assert corr==7 and count>=1
        _,ln=struct.unpack_from('>ih',msg,8);host=msg[14:14+ln].decode();advertised=struct.unpack_from('>i',msg,14+ln)[0]
        assert host=='localhost' and advertised==port,(host,advertised,port)

def mcp_probe(port):
    path='/mcp';sid=None;protocol='2025-03-26'
    def call(method,params,id=None):
        nonlocal sid,protocol
        msg={'jsonrpc':'2.0','method':method,'params':params}
        if id is not None:msg['id']=id
        headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
        if sid: headers.update({'Mcp-Session-Id':sid,'MCP-Protocol-Version':protocol})
        body,resp=http(port,path,data=json.dumps(msg).encode(),headers=headers)
        sid=next((v for k,v in resp.items() if k.lower()=='mcp-session-id'),sid)
        if id is None:return None
        if body.lstrip().startswith('{'):value=json.loads(body)
        else:
            events=[json.loads(x[6:]) for x in body.splitlines() if x.startswith('data: ')]
            value=next(v for v in events if v.get('id')==id)
        assert 'error' not in value,value
        return value['result']
    init=retry(lambda:call('initialize',{'protocolVersion':protocol,'capabilities':{},'clientInfo':{'name':'compose-smoke','version':'1.0'}},1),seconds=180)
    protocol=init['protocolVersion'];call('notifications/initialized',{})
    tools=call('tools/list',{},2); names={t['name'] for t in tools['tools']};assert {'qdrant-store','qdrant-find'}<=names,names
    for i,(text,src) in enumerate([('合成測試：青色蘋果 sample-alpha','alpha'),('合成測試：青色蘋果 sample-beta','beta')],3):
        result=call('tools/call',{'name':'qdrant-store','arguments':{'information':text,'metadata':{'source':src}}},i);assert not result.get('isError'),result
    both=call('tools/call',{'name':'qdrant-find','arguments':{'query':'青色蘋果'}},5)
    assert not both.get('isError') and all(x in json.dumps(both) for x in ('sample-alpha','sample-beta'))
    found=call('tools/call',{'name':'qdrant-find','arguments':{'query':'青色蘋果','filter':{'source':'alpha'}}},6)
    txt=json.dumps(found,ensure_ascii=False);assert not found.get('isError') and 'sample-alpha' in txt and 'sample-beta' not in txt,txt[:1000]

def verify(name, c, ports, control_center=False):
    def ce(service,*cmd,input_text=None):return c(['exec','-T',service,*cmd],input_text=input_text).stdout.strip()
    if name=='awsdynamodb_local':retry(lambda:dynamodb_list(ports['DYNAMODB_PORT']))
    elif name.startswith('clickhouse_'):
        assert ce('clickhouse','sh','-c','clickhouse-client --user "$CLICKHOUSE_USER" --password "$CLICKHOUSE_PASSWORD" --query "SELECT 1"')=='1'
    elif name=='mysql_8.3':assert ce('db','sh','-c','MYSQL_PWD="$MYSQL_PASSWORD" mysql -h 127.0.0.1 -u "$MYSQL_USER" "$MYSQL_DATABASE" -N -e "SELECT 1"')=='1'
    elif name=='postgres_16.1':
        assert ce('db','sh','-c','PGPASSWORD="$POSTGRES_PASSWORD" psql -h 127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Atc "SELECT 1"')=='1'
        retry(lambda:http(ports['ADMINER_PORT']))
    elif name.startswith('redis_'):
        assert ce('redis','redis-cli','SET','compose_smoke','ok')=='OK';assert ce('redis','redis-cli','GET','compose_smoke')=='ok'
    elif name=='nsq':
        retry(lambda:http(ports['NSQD_HTTP_PORT'],'/ping'));http(ports['NSQD_HTTP_PORT'],'/pub?topic=compose-smoke',data=b'synthetic')
        stats=json.loads(http(ports['NSQD_HTTP_PORT'],'/stats?format=json')[0]);assert any(t['topic_name']=='compose-smoke' and t['message_count']>=1 for t in stats['topics'])
        retry(lambda:http(ports['NSQ_ADMIN_PORT']))
    elif name=='jaeger':
        port=ports['JAEGER_OTLP_HTTP_PORT'];trace=uuid.uuid4().hex;span=uuid.uuid4().hex[:16];now=time.time_ns()
        payload={'resourceSpans':[{'resource':{'attributes':[{'key':'service.name','value':{'stringValue':'compose-smoke'}}]},'scopeSpans':[{'scope':{'name':'smoke'},'spans':[{'traceId':trace,'spanId':span,'name':'synthetic-span','kind':1,'startTimeUnixNano':str(now),'endTimeUnixNano':str(now+1000000)}]}]}]}
        retry(lambda:http(port,'/v1/traces',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'}))
        def read():
            result=json.loads(http(ports['JAEGER_UI_PORT'],f'/api/traces/{trace}')[0]);assert result.get('data')
        retry(read)
    elif name=='kafka_7.7.0':
        retry(lambda:kafka_host_metadata(ports['KAFKA_PORT']))
        ce('kafka-broker','kafka-topics','--bootstrap-server','kafka-broker:29092','--create','--topic','compose-smoke','--partitions','1','--replication-factor','1')
        ce('kafka-broker','kafka-console-producer','--bootstrap-server','kafka-broker:29092','--topic','compose-smoke',input_text='synthetic\n')
        out=ce('kafka-broker','kafka-console-consumer','--bootstrap-server','kafka-broker:29092','--topic','compose-smoke','--from-beginning','--max-messages','1','--timeout-ms','15000');assert 'synthetic' in out
        assert isinstance(json.loads(http(ports['SCHEMA_REGISTRY_PORT'],'/subjects')[0]),list);retry(lambda:http(ports['KAFKA_UI_PORT']))
        if control_center: retry(lambda:http(ports['CONTROL_CENTER_PORT'],'/health'), seconds=180)
    elif name=='qdrant_mcp_hybrid':
        assert 'result' in json.loads(http(ports['QDRANT_PORT'],'/collections')[0]);mcp_probe(ports['MCP_PORT'])
    else:raise ValueError(name)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('templates',nargs='*');parser.add_argument('--context',default='');parser.add_argument('--config-only',action='store_true');parser.add_argument('--control-center',action='store_true',help='also start and probe optional Kafka Control Center');args=parser.parse_args()
    if not __debug__:
        parser.error('Smoke checks require assertions. Run Python without -O or PYTHONOPTIMIZE.')
    available = {p.parent.name for p in ROOT.glob('*/docker-compose.yml')
                 if p.is_file() and not p.is_symlink() and not p.parent.is_symlink()}
    names = args.templates or sorted(available)
    if not names or not set(names) <= available:
        parser.error('Expected a template directory name from this repository')
    docker=['docker']+(['--context',args.context] if args.context else [])
    results=[]
    for name in names:
        source=ROOT/name
        with tempfile.TemporaryDirectory(prefix='compose-smoke-') as temp:
            dest=Path(temp)/name
            copy_template(source, dest)
            raw=(dest/'docker-compose.yml').read_text()
            variables=set(VAR.findall(raw))
            env={k:v for k,v in os.environ.items() if k not in variables and not k.startswith('COMPOSE_')}
            used=set()
            ports={key:free_port(used) for key in set(PORT.findall(raw))}
            env.update({k:str(v) for k,v in ports.items()})
            run([str(ROOT/'scripts/init-env.sh'),str(dest)],cwd=dest,env=env)
            project='compose-smoke-'+uuid.uuid4().hex[:10];base=docker+['compose','--project-name',project,'--project-directory',str(dest),'-f',str(dest/'docker-compose.yml')]
            if args.control_center and name=='kafka_7.7.0':base+=['--profile','control-center']
            def c(cmd,**kwargs):return run(base+cmd,cwd=dest,env=env,**kwargs)
            success = started = False
            t = time.monotonic()
            stage = 'config'
            message = 'interrupted'
            print('START',name,flush=True)
            try:
                config=json.loads(c(['--profile','*','config','--format','json']).stdout)
                assert config['name'] == project
                published = []
                for svc in config['services'].values():
                    assert 'container_name' not in svc
                    for port in svc.get('ports',[]):
                        assert port.get('host_ip') == '127.0.0.1'
                        published.append(int(port['published']))
                assert sorted(published) == sorted(ports.values())
                if not args.config_only:
                    stage='compose up'
                    started=True;c(['up','-d','--build','--wait','--wait-timeout','240'],timeout=720)
                    stage='runtime probe'
                    verify(name,c,ports,args.control_center)
                success=True;message='config' if args.config_only else 'runtime probe'
            except Exception as exc:
                message=f'{stage} failed ({failure(exc)})'
                print('FAIL',name,message,flush=True)
            finally:
                if started:
                    try:
                        c(['down','-v','--remove-orphans','--rmi','local'],timeout=120)
                    except Exception as exc:
                        success=False
                        message+=f'; cleanup failed for {project} ({failure(exc)})'
                        print(message,flush=True)
                row={'template':name,'ok':success,'check':message[:200],'elapsed_s':round(time.monotonic()-t,1)};results.append(row);print('RESULT '+json.dumps(row),flush=True)
    print('SUMMARY '+json.dumps(results,ensure_ascii=False),flush=True)
    return 0 if all(x['ok'] for x in results) else 1
if __name__=='__main__':raise SystemExit(main())
