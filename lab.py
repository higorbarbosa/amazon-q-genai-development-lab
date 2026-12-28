"""Run in us-east-1 with disposable, synthetic samples only."""
import json, sys, time, uuid, pathlib, urllib.request, urllib.error
import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest

REGION = 'us-east-1'
ses = boto3.Session(region_name=REGION)
cf = ses.client('cloudformation')
state = pathlib.Path('run.json')
samples = {
    'delivery': 'My order was due yesterday. I travel tomorrow and need it before I leave.',
    'billing': 'You charged my card twice for one order. Please check the duplicate.',
    'other': 'Where can I change my preferred display language?',
}
cmd = sys.argv[1]
if cmd == 'deploy':
    if state.exists():
        sys.exit('Existing run.json. Check status before starting again.')
    name = 'supportdesk-' + uuid.uuid4().hex[:8]
    path = pathlib.Path('template.json')
    template = path.read_text()
    cf.validate_template(TemplateBody=template)
    print('Validated', name, REGION, flush=True)
    sid = cf.create_stack(StackName=name, TemplateBody=template,
                          Capabilities=['CAPABILITY_IAM'], Tags=[{'Key':'Lab','Value':'SupportDesk'}])['StackId']
    state.write_text(json.dumps({'name':name,'id':sid}))
    cf.get_waiter('stack_create_complete').wait(StackName=sid, WaiterConfig={'Delay':5,'MaxAttempts':90})
run = json.loads(state.read_text())
sid, name = run['id'], run['name']
stack = cf.describe_stacks(StackName=sid)['Stacks'][0]
assert stack['StackName'] == name and name.startswith('supportdesk-') and {'Key':'Lab','Value':'SupportDesk'} in stack['Tags']
out = {p['OutputKey']:p['OutputValue'] for p in stack.get('Outputs',[])}
print(name, stack['StackStatus'], REGION)
if cmd in ('deploy','status'):
    print(json.dumps(out,indent=2))
    for r in cf.list_stack_resources(StackName=sid)['StackResourceSummaries']:
        print(f"{r['LogicalResourceId']:18} {r['ResourceType']:36} {r['ResourceStatus']}")
elif cmd == 'cleanup':
    if stack['StackStatus'] != 'DELETE_COMPLETE':
        cf.delete_stack(StackName=sid)
        cf.get_waiter('stack_delete_complete').wait(StackName=sid,WaiterConfig={'Delay':5,'MaxAttempts':90})
    print('DELETE_COMPLETE',name)
    state.unlink()
elif cmd == 'config':
    gw=ses.client('apigatewayv2')
    for r in gw.get_routes(ApiId=out['ApiId'])['Items']:
        print(r['RouteKey'], r['AuthorizationType'])
    fn=ses.client('lambda').get_function_configuration(FunctionName=out['FunctionName'])
    for k in ['FunctionName','Runtime','MemorySize','Timeout','State']:
        print(k,fn[k])
    print('Table',out['Table'],ses.resource('dynamodb').Table(out['Table']).table_status)
elif cmd == 'records':
    rows=ses.resource('dynamodb').Table(out['Table']).scan(ConsistentRead=True)['Items']
    print('Stored decisions:',len(rows))
    for row in rows:
        print(json.dumps(row,default=int,sort_keys=True))
elif cmd == 'logs':
    events=ses.client('logs').filter_log_events(logGroupName='/aws/lambda/'+out['FunctionName'],
        filterPattern='{ $.requestId = * }')['events']
    for e in events:
        print(e['message'].strip())
elif cmd in ('delivery','billing','other','invalid','unsigned'):
    url=out['Endpoint']+'/triage'
    text=samples.get(cmd,' ' if cmd=='invalid' else samples['delivery'])
    body=json.dumps({'ticket':text}).encode()
    req=AWSRequest(method='POST',url=url,data=body,headers={'Content-Type':'application/json'})
    if cmd!='unsigned':
        SigV4Auth(ses.get_credentials().get_frozen_credentials(),'execute-api',REGION).add_auth(req)
    start=time.monotonic()
    try:
        response=urllib.request.urlopen(urllib.request.Request(url,data=body,headers=dict(req.headers)), timeout=35)
    except urllib.error.HTTPError as e:
        response=e
    data=json.load(response)
    ms=round((time.monotonic()-start)*1000)
    print(text, '\nHTTP',response.code,ms,'ms')
    print(json.dumps(data,indent=2,ensure_ascii=False))
    assert response.code == {'invalid':400,'unsigned':403}.get(cmd,200)
    if response.code==200:
        run.setdefault('results',[]).append(dict(ticket=text,ms=ms,**data))
        state.write_text(json.dumps(run))
elif cmd == 'report':
    results=json.dumps(run['results']).replace('<','\\u003c')
    pathlib.Path('supportdesk.html').write_text(pathlib.Path('web/report.html').read_text().replace('/*DATA*/',results))
    print('Open supportdesk.html locally. Contains synthetic tickets only.')
else:
    sys.exit('Unknown command')
