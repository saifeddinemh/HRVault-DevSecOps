import os, logging, json, uuid, hmac
from flask import Flask, request, session, abort, redirect, render_template_string, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import psycopg
from psycopg.rows import dict_row
app=Flask(__name__)
app.secret_key=os.environ['SESSION_KEY']
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=os.getenv('COOKIE_SECURE','1')=='1')
logging.basicConfig(level=logging.INFO,format='%(message)s')
def db(): return psycopg.connect(os.environ['DATABASE_URL'],row_factory=dict_row)
def event(kind): app.logger.warning(json.dumps({'event':kind,'correlation_id':request.environ.get('correlation_id'),'path':request.path,'actor':session.get('uid')}))
@app.before_request
def before():
 request.environ['correlation_id']=str(uuid.uuid4())
 if request.method=='POST':
  expected=session.get('csrf')
  supplied=request.form.get('csrf')
  if not expected or not supplied or not hmac.compare_digest(expected,supplied):
   event('csrf_denied')
   abort(403)
@app.after_request
def after(r):
 r.headers['X-Request-ID']=request.environ['correlation_id']; r.headers['X-Content-Type-Options']='nosniff'; r.headers['Content-Security-Policy']="default-src 'self'; frame-ancestors 'none'; form-action 'self'"; r.headers['Cache-Control']='no-store'; return r
@app.cli.command('init-db')
def init():
 with db() as c:
  c.execute('CREATE TABLE IF NOT EXISTS employees (id serial PRIMARY KEY, username text UNIQUE NOT NULL, password_hash text NOT NULL, role text NOT NULL, salary integer NOT NULL)')
  c.execute('CREATE TABLE IF NOT EXISTS leaves (id serial PRIMARY KEY, employee_id integer REFERENCES employees(id), reason text NOT NULL, status text DEFAULT \'pending\')')
  for name,role,salary in [('alice','employee',1500),('bob','employee',1800),('rh','hr',2500),('admin','admin',3000)]:
   c.execute('INSERT INTO employees(username,password_hash,role,salary) VALUES (%s,%s,%s,%s) ON CONFLICT(username) DO NOTHING',(name,generate_password_hash(os.environ['DEMO_PASSWORD']),role,salary))
@app.get('/health')
def health(): return {'status':'ok'}
@app.get('/login')
def login_page():
 session['csrf']=uuid.uuid4().hex
 return render_template_string('<h1>HRVault â€” Connexion</h1><form method="post"><input type="hidden" name="csrf" value="{{c}}"><input name="username" required><input name="password" type="password" required><button>Connexion</button></form>',c=session['csrf'])
@app.post('/login')
def login():
 with db() as c: u=c.execute('SELECT * FROM employees WHERE username=%s',(request.form.get('username',''),)).fetchone()
 if not u or not check_password_hash(u['password_hash'],request.form.get('password','')): event('login_failed'); abort(401)
 session.clear(); session.update(uid=u['id'],role=u['role'],csrf=uuid.uuid4().hex); return redirect('/')
def authenticated():
 if not session.get('uid'): abort(401)
def privileged():
 authenticated()
 if session['role'] not in ('hr','admin'): event('access_denied'); abort(403)
@app.get('/')
def home():
 if not session.get('uid'): return redirect('/login')
 return render_template_string('<h1>HRVault</h1><p>Role: {{r}}</p><a href="/employees/{{uid}}">Mon dossier</a> | <a href="/leaves">CongÃ©s</a>{% if r in ["hr","admin"] %} | <a href="/employees">EmployÃ©s</a>{% endif %}<form method="post" action="/logout"><input type="hidden" name="csrf" value="{{c}}"><button>DÃ©connexion</button></form>',r=session['role'],uid=session['uid'],c=session['csrf'])
@app.post('/logout')
def logout(): session.clear(); return redirect('/login')
@app.get('/employees/<int:uid>')
def employee(uid):
 authenticated()
 if uid!=session['uid'] and session['role'] not in ('hr','admin'): event('access_denied'); abort(403)
 with db() as c: u=c.execute('SELECT id,username,role,salary FROM employees WHERE id=%s',(uid,)).fetchone()
 if not u: abort(404)
 return jsonify(u)
@app.get('/employees')
def employees():
 privileged()
 with db() as c: rows=c.execute('SELECT id,username,role,salary FROM employees WHERE username ILIKE %s',('%'+request.args.get('q','')+'%',)).fetchall()
 return jsonify(rows)
@app.route('/leaves',methods=['GET','POST'])
def leaves():
 authenticated()
 with db() as c:
  if request.method=='POST':
   reason=request.form.get('reason','').strip()
   if not 1<=len(reason)<=500: abort(400)
   c.execute('INSERT INTO leaves(employee_id,reason) VALUES (%s,%s)',(session['uid'],reason)); return redirect('/leaves')
  rows=c.execute('SELECT * FROM leaves WHERE employee_id=%s OR %s IN (\'hr\',\'admin\')',(session['uid'],session['role'])).fetchall()
 return render_template_string('<h1>CongÃ©s</h1><form method="post"><input type="hidden" name="csrf" value="{{c}}"><textarea name="reason" maxlength="500" required></textarea><button>Envoyer</button></form>{% for l in rows %}<p>{{l.id}} â€” {{l.reason}} â€” {{l.status}}</p>{% if role in ["hr","admin"] %}<form method="post" action="/leaves/{{l.id}}/approve"><input type="hidden" name="csrf" value="{{c}}"><button>Approuver</button></form>{% endif %}{% endfor %}',rows=rows,c=session['csrf'],role=session['role'])
@app.post('/leaves/<int:lid>/approve')
def approve(lid):
 privileged()
 with db() as c: c.execute("UPDATE leaves SET status='approved' WHERE id=%s",(lid,))
 return redirect('/leaves')
@app.get('/admin/users')
def admin():
 authenticated()
 if session['role']!='admin': event('access_denied'); abort(403)
 with db() as c: return jsonify(c.execute('SELECT id,username,role FROM employees').fetchall())

