"""Same-user API client: never prints the local bearer credential."""
import argparse
import json
import urllib.request

from bridge.settings import load_settings
from extensions.security.token import local_token


def request(path, body=None):
    settings = load_settings()
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(f'http://127.0.0.1:{settings.port}/api/'+path,data=data,
                                 headers={'Authorization':'Bearer '+local_token(),
                                          'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=15) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=['status','stop','tasks','models','resources','ask','cancel','emergency-stop','resume'])
    parser.add_argument('value',nargs='?')
    args = parser.parse_args()
    paths = {'status':'health','stop':'shutdown'}
    body = {} if args.action in ('stop','emergency-stop','resume') else None
    path = paths.get(args.action,args.action)
    if args.action=='ask':
        if not args.value: parser.error('ask requires a prompt')
        path,body = 'tasks',{'prompt':args.value}
    if args.action=='cancel':
        import re
        if not args.value or not re.fullmatch('[a-f0-9]{32}',args.value): parser.error('cancel requires a task ID')
        path,body = f'tasks/{args.value}/cancel',{}
    print(json.dumps(request(path,body),indent=2,ensure_ascii=True))


if __name__=='__main__': main()
