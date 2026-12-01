from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
import re
class Handler(SimpleHTTPRequestHandler):
 def do_GET(self):
  if re.match(r'^/(?:[1-9][0-9]*|overview)(?:\?.*)?$',self.path): self.path='/'
  return super().do_GET()
if __name__=='__main__':
 ThreadingHTTPServer(('127.0.0.1',8893),partial(Handler,directory=str(__import__('pathlib').Path(__file__).resolve().parent/'dist'))).serve_forever()
