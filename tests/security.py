import os,re,urllib.request,urllib.parse,urllib.error,http.cookiejar
base=os.getenv('BASE_URL','http://127.0.0.1:8080')
def client(): return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def call(c,path,data=None):
 try:
  with c.open(base+path, None if data is None else urllib.parse.urlencode(data).encode()) as r: return r.status,r.read().decode()
 except urllib.error.HTTPError as e: return e.code,e.read().decode()
def csrf(html): return re.search(r'name="csrf" value="([^"]+)"',html).group(1)
def login(name):
 c=client(); _,page=call(c,'/login'); status,_=call(c,'/login',{'csrf':csrf(page),'username':name,'password':os.environ['DEMO_PASSWORD']}); assert status==200; return c
alice=login('alice'); hr=login('rh')
assert call(alice,'/employees/1')[0]==200
assert call(alice,'/employees/2')[0]==403
assert call(alice,'/employees')[0]==403
assert call(hr,'/employees/2')[0]==200
_,page=call(alice,'/leaves'); token=csrf(page)
assert call(alice,'/leaves',{'csrf':token,'reason':'<b>test</b>'})[0]==200
assert '&lt;b&gt;test&lt;/b&gt;' in call(alice,'/leaves')[1]
assert call(alice,'/leaves/1/approve',{'csrf':token})[0]==403
assert call(alice,'/admin/users')[0]==403
print('Authenticated regression checks passed')
