"""WSGI boundary for existing application handlers, without an HTTP socket parser.

Waitress owns framing, connections and request buffering. Handler business logic
owns authorization, CSRF, forms, routes and response security headers.
"""
from email.message import Message
from http import HTTPStatus
import tempfile
import os
import sqlite3
import threading
import time
from urllib.parse import quote_from_bytes, urlparse
import server


class Request(server.Handler):
    def __init__(self, env):
        # Deliberately do not call BaseHTTPRequestHandler.__init__/handle/setup.
        self.command=env['REQUEST_METHOD']
        self.request_version=env.get('SERVER_PROTOCOL','HTTP/1.1')
        self.path=quote_from_bytes(env.get('PATH_INFO','/').encode('latin-1'),safe='/')
        if env.get('QUERY_STRING'):self.path+='?'+env['QUERY_STRING']
        self.client_address=(env.get('REMOTE_ADDR',''),0)
        self.headers=Message()
        for key,value in env.items():
            if key.startswith('HTTP_'):self.headers[key[5:].replace('_','-')]=value
        for key in ('CONTENT_LENGTH','CONTENT_TYPE'):
            if env.get(key):self.headers[key.replace('_','-')]=env[key]
        self.rfile=env['wsgi.input']
        self.wfile=tempfile.SpooledTemporaryFile(max_size=1024*1024,mode='w+b')
        self.status=200;self.response_headers=[];self._headers_buffer=[]
        self.new_session=None

    def send_response(self, code, message=None):
        self.status=code;self.response_headers=[]

    def send_header(self, name, value):
        if name.lower() not in {'connection','transfer-encoding','keep-alive','upgrade','server','date'}:
            self.response_headers.append((name,str(value)))

    def flush_headers(self):
        self._headers_buffer=[]  # WSGI start_response sends headers, never raw HTTP.

    def log_message(self,*args):pass


class Application:
    def __init__(self, profile, base_url, log=lambda *args,**kwargs:None):
        self.profile=profile;self.origin=urlparse(base_url);self.log=log
        self.condition=threading.Condition();self.active=0;self.draining=False

    def drain(self, timeout=30):
        with self.condition:
            self.draining=True
            return self.condition.wait_for(lambda:self.active==0,timeout)

    def __call__(self, env, start_response):
        with self.condition:
            if self.draining:
                start_response('503 Service Unavailable',[('Content-Type','text/plain'),('Retry-After','5')])
                return [b'Server qayta ishga tushmoqda. Qayta urinib koring.']
            self.active+=1
        request=None;started=time.monotonic()
        try:
            # Waitress retains this header only for the configured trusted proxy.
            # Direct HTTP and unsafe methods still fail the HTTPS guard below.
            if (self.profile=='https-staging' and env.get('wsgi.url_scheme')=='http'
                and env.get('HTTP_X_FORWARDED_PROTO')=='http'
                and env.get('HTTP_HOST','').lower()==self.origin.netloc.lower()
                and env['REQUEST_METHOD'] in ('GET','HEAD')):
                target=self.origin._replace(path=quote_from_bytes(env.get('PATH_INFO','/').encode('latin-1'),safe='/'),query=env.get('QUERY_STRING',''),fragment='').geturl()
                start_response('308 Permanent Redirect',[('Location',target),('Cache-Control','no-store'),('Content-Length','0')])
                self.log('https_redirect',status=308)
                return []
            if self.profile=='https-staging' and (env.get('wsgi.url_scheme')!='https' or env.get('HTTP_HOST','').lower()!=self.origin.netloc.lower()):
                self.log('proxy_rejected',status=400)
                start_response('400 Bad Request',[('Content-Type','text/plain'),('Cache-Control','no-store')])
                return [b'HTTPS proxy konfiguratsiyasi mos emas.']
            if env.get('PATH_INFO') == '/healthz' and env['REQUEST_METHOD'] in ('GET','HEAD'):
                from service_health import check
                healthy=check(server.DB,os.environ.get('HAO_STATE_PATH',''))
                code='200 OK' if healthy else '503 Service Unavailable'
                start_response(code,[('Content-Type','application/json'),('Cache-Control','no-store')])
                self.log('health',healthy=healthy)
                return [] if env['REQUEST_METHOD']=='HEAD' else [b'{"status":"ok"}' if healthy else b'{"status":"unavailable"}']
            request=Request(env)
            method={'GET':request.do_GET,'HEAD':request.do_HEAD,'POST':request.do_POST}.get(request.command)
            if method:method()
            else:request.send_error(405)
            request.wfile.seek(0)
            reason=HTTPStatus(request.status).phrase
            start_response(f'{request.status} {reason}',request.response_headers)
            # Body is already produced and session committed; file wrapper owns close.
            body=request.wfile;request.wfile=None
            return FileBody(body,request.command=='HEAD' or request.status in (204,304))
        except Exception as error:
            if request:request.status=500
            self.log('application_error',kind=type(error).__name__,sqlite_code=getattr(error,'sqlite_errorcode',None))
            start_response('500 Internal Server Error',[('Content-Type','text/plain'),('Cache-Control','no-store')])
            return [b'Server xatosi. Keyinroq urinib koring.']
        finally:
            if server.persistent_state():server.persistent_state().finish(False)
            if request and request.wfile:request.wfile.close()
            if request:self.log('response',status=request.status,milliseconds=round((time.monotonic()-started)*1000,2))
            with self.condition:self.active-=1;self.condition.notify_all()


class FileBody:
    def __init__(self, file, empty=False):self.file=file;self.empty=empty
    def __iter__(self):
        if not self.empty:
            while data:=self.file.read(65536):yield data
    def close(self):self.file.close()
