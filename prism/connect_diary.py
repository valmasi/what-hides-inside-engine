"""Local Windows/Mac/Linux authorisation. Requires Python 3.10+, gh and an existing Desktop OAuth JSON."""
import json,sys,hashlib,secrets,base64,subprocess,webbrowser
from http.server import HTTPServer,BaseHTTPRequestHandler
from urllib import request,parse
from pathlib import Path
from time import monotonic
REPO='valmasi/what-hides-inside-engine'
CHANNEL='UC0FOZ86bR7OBY23XxuI95ww'
def setup():
    subprocess.run(['gh','auth','status','--hostname','github.com'],check=True,capture_output=True)
    config=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))['installed']
    state=secrets.token_urlsafe(32)
    verifier=secrets.token_urlsafe(64)
    challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
    class Redirect(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            q=parse.parse_qs(parse.urlsplit(self.path).query)
            if q.get('state')!=[state] or 'code' not in q:
                self.send_error(400);return
            self.server.code=q['code'][0]
            self.send_response(200);self.end_headers()
            self.wfile.write(b'Return to the terminal to check the selected channel.')
    with HTTPServer(('127.0.0.1',0),Redirect) as server:
        uri='http://127.0.0.1:%d/'%server.server_port
        server.timeout=1
        params=dict(client_id=config['client_id'],redirect_uri=uri,response_type='code',state=state,
                    code_challenge=challenge,code_challenge_method='S256',access_type='offline',prompt='consent select_account',
                    scope='https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly')
        print('Choose My Diary (@mydiary9184) in Google. Existing channel authorisations stay separate.')
        webbrowser.open('https://accounts.google.com/o/oauth2/v2/auth?'+parse.urlencode(params))
        deadline=monotonic()+300
        while not hasattr(server,'code') and monotonic()<deadline:server.handle_request()
        if not hasattr(server,'code'):raise SystemExit('Consent timed out. Nothing stored.')
    creds={k:config[k] for k in ('client_id','client_secret')}
    form=parse.urlencode(dict(creds,code=server.code,redirect_uri=uri,code_verifier=verifier,grant_type='authorization_code')).encode()
    token=json.load(request.urlopen('https://oauth2.googleapis.com/token',form,timeout=30))
    req=request.Request('https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true',headers={'Authorization':'Bearer '+token['access_token']})
    mine=json.load(request.urlopen(req,timeout=30))['items']
    if len(mine)!=1 or mine[0]['id']!=CHANNEL or mine[0]['snippet'].get('customUrl','').lower()!='@mydiary9184':
        raise SystemExit('Wrong channel. Nothing stored. Choose @mydiary9184.')
    creds['refresh_token']=token['refresh_token']
    subprocess.run(['gh','secret','set','MYDIARY_OAUTH','--env','publish','--repo',REPO],input=json.dumps(creds),text=True,check=True)
    print('Verified My Diary and saved only its separate GitHub environment secret. No upload performed.')
if __name__=='__main__':
    try:setup()
    except Exception as err:raise SystemExit('Setup failed ('+type(err).__name__+'). Check the Desktop OAuth JSON, GitHub CLI login and repository permissions.') from None
