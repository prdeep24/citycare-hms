var P={hospital:"M3 21V7l9-4 9 4v14M9 21v-6h6v6M12 8v4M10 10h4",dash:"M3 3h8v8H3zM13 3h8v5h-8zM13 10h8v11h-8zM3 13h8v8H3z",user:"M12 12a4 4 0 100-8 4 4 0 000 8zM4 21a8 8 0 0116 0",userplus:"M10 12a4 4 0 100-8 4 4 0 000 8zM2 21a8 8 0 0114 0M19 8v6M16 11h6",users:"M9 11a3.5 3.5 0 100-7 3.5 3.5 0 000 7zM2 20a7 7 0 0114 0M17 4a3.5 3.5 0 010 7M22 20a7 7 0 00-4-6",plus:"M12 5v14M5 12h14",trash:"M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13",edit:"M4 20h4L19 9l-4-4L4 16zM14 6l4 4",swap:"M7 4l-4 4 4 4M3 8h14M17 20l4-4-4-4M21 16H7",cal:"M4 6h16v14H4zM4 10h16M8 3v4M16 3v4",bed:"M3 18V6M3 14h18v4M21 14v-3a3 3 0 00-3-3h-7v6",file:"M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6",pill:"M8 16l8-8a3.5 3.5 0 00-5-5l-8 8a3.5 3.5 0 005 5zM9 9l5 5",flask:"M9 3h6M10 3v6l-5 9a2 2 0 002 3h10a2 2 0 002-3l-5-9V3",check:"M5 13l4 4L19 7",search:"M11 18a7 7 0 100-14 7 7 0 000 14zM21 21l-5-5",eye:"M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zM12 15a3 3 0 100-6 3 3 0 000 6z",logout:"M9 4H4v16h5M16 8l4 4-4 4M20 12H9",key:"M14 10a4 4 0 11-3 3L3 21v-3h3v-3h3l2-2",tasks:"M4 6l2 2 3-3M12 7h8M4 14l2 2 3-3M12 15h8",clock:"M12 21a9 9 0 100-18 9 9 0 000 18zM12 7v5l3 2",heart:"M12 20s-8-5-8-11a4.5 4.5 0 018-2.5A4.5 4.5 0 0120 9c0 6-8 11-8 11z",shield:"M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z",minus:"M5 12h14",x:"M6 6l12 12M18 6L6 18",down:"M12 4v12M6 11l6 6 6-6M5 20h14",list:"M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"};
function ic(n){return '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="'+(P[n]||P.list)+'"/></svg>'}
function $(i){return document.getElementById(i)}
function E(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function cap(s){return s?s.charAt(0).toUpperCase()+s.slice(1):''}
function by(a,id){return a.filter(function(x){return x.id==id})[0]}
function nx(l,c){return l[(l.indexOf(c)+1)%l.length]}
function ini(n){return n.replace(/^Dr\.?\s*/i,'').split(' ').map(function(w){return w[0]}).join('').slice(0,2).toUpperCase()}
function pc(id){return 'PT-'+(1000+id)}
function isr(){return Array.prototype.slice.call(arguments).indexOf(U.role)>-1}
function dt(s){return s?s.replace('T',' ').slice(0,16):''}
var ROLES={admin:'Admin',doctor:'Doctor',receptionist:'Receptionist',nurse:'Nurse',pharmacist:'Pharmacist',lab:'Lab technician'};
var T=localStorage.getItem('hms_t'),U=null,tab=null,C={},pq='',pf='all',fu=null;
var MENU={admin:[['dashboard','Dashboard','dash'],['patients','Patients','user'],['appointments','Appointments','cal'],['beds','Beds and wards','bed'],['billing','Billing','file'],['inventory','Pharmacy stock','pill'],['rx','Prescriptions','file'],['lab','Lab reports','flask'],['staff','Staff','users'],['audit','Audit log','list']],
doctor:[['dashboard','Dashboard','dash'],['myp','My patients','user'],['appointments','Appointments','cal'],['rx','Prescriptions','file'],['lab','Lab reports','flask']],
receptionist:[['dashboard','Dashboard','dash'],['patients','Register patient','userplus'],['appointments','Appointments','cal'],['billing','Billing','file']],
nurse:[['dashboard','Dashboard','dash'],['tasks','My tasks','tasks'],['patients','Patient vitals','heart'],['beds','Bed status','bed'],['lab','Lab reports','flask']],
pharmacist:[['dashboard','Dashboard','dash'],['inventory','Medicine stock','pill'],['rx','Prescriptions','file']],
lab:[['dashboard','Dashboard','dash'],['lab','Lab tests','flask']]};
var NEED={dashboard:['dashboard','wards'],patients:['patients','doctors'],myp:['patients'],appointments:['appointments','patients','doctors'],beds:['wards','patients'],billing:['invoices','patients'],inventory:['medicines'],lab:['lab','patients'],rx:['prescriptions','patients','medicines'],staff:['users'],tasks:['tasks'],audit:['audit'],profile:[]};
function toast(m){var t=$('toast');t.textContent=m;t.classList.add('show');clearTimeout(t.h);t.h=setTimeout(function(){t.classList.remove('show')},2600)}
function show(id){['auth','forgot','app'].forEach(function(x){$(x).classList.toggle('hidden',x!=id)})}
async function api(m,u,b){
 var h={'Content-Type':'application/json'};if(T)h.Authorization='Bearer '+T;
 var r=await fetch('/api'+u,{method:m,headers:h,body:b?JSON.stringify(b):undefined});
 if(r.status==401&&T&&u!='/auth/login'){logout('Session expired. Please log in again.');throw new Error('Session expired')}
 var d=r.status==204?null:await r.json().catch(function(){return null});
 if(!r.ok){var x=d&&d.detail;throw new Error(typeof x=='string'?x:Array.isArray(x)?x.map(function(i){return (i.loc||[]).slice(-1)+': '+i.msg}).join(', '):'Request failed')}
 return d}
function logout(msg){T=null;U=null;localStorage.removeItem('hms_t');$('lu').value='';$('lp').value='';show('auth');if(msg)toast(msg)}

/* auth screens */
$('lb').onclick=async function(){
 var u=$('lu').value.trim(),p=$('lp').value;if(!u||!p)return toast('Enter username and password');
 try{var d=await api('POST','/auth/login',{username:u,password:p});T=d.token;U=d.user;localStorage.setItem('hms_t',T);start()}catch(e){toast(e.message)}};
['lu','lp'].forEach(function(i){$(i).addEventListener('keydown',function(e){if(e.key=='Enter')$('lb').click()})});
$('gf').onclick=function(){$('f1').classList.remove('hidden');$('f2').classList.add('hidden');$('fu').value='';show('forgot')};
$('gl').onclick=function(){show('auth')};
$('fsend').onclick=async function(){
 var u=$('fu').value.trim();if(!u)return toast('Enter your username');
 try{var d=await api('POST','/auth/forgot',{username:u});fu=u;$('f1').classList.add('hidden');$('f2').classList.remove('hidden');
  var dm=$('dm');if(d.demo_code){dm.innerHTML='Demo mode: your code is <b>'+d.demo_code+'</b>';dm.classList.remove('hidden')}else dm.classList.add('hidden');toast(d.message)}catch(e){toast(e.message)}};
$('freset').onclick=async function(){
 var c=$('fc').value.trim(),a=$('fn').value,b=$('fk').value;
 if(a!==b)return toast('Passwords do not match');
 try{await api('POST','/auth/reset',{username:fu,code:c,new_password:a});['fc','fn','fk'].forEach(function(i){$(i).value=''});show('auth');toast('Password updated. Please log in.')}catch(e){toast(e.message)}};
$('lout').onclick=function(){logout('Logged out')};
fetch('/api/auth/demo').then(function(r){return r.json()}).then(function(d){
 if(!d.enabled)return;var rh=$('rh');rh.classList.remove('hidden');
 rh.innerHTML='<b>Demo accounts</b> (click to fill)<div class="chips">'+d.accounts.map(function(a){return '<span class="chip" data-u="'+a.username+'" data-p="'+a.password+'">'+ROLES[a.role]+': '+a.username+'</span>'}).join('')+'</div>'}).catch(function(){});
document.addEventListener('click',function(e){var c=e.target.closest('.chip');if(c){$('lu').value=c.dataset.u;$('lp').value=c.dataset.p}});

async function boot(){if(T){try{U=await api('GET','/auth/me');return start()}catch(e){T=null}}show('auth')}
function start(){
 $('rl').textContent=ROLES[U.role];$('un').textContent=U.name;$('ua').textContent=ini(U.name);$('hs').textContent='logged in as '+ROLES[U.role].toLowerCase();
 var m=MENU[U.role].concat([['profile','My account','shield']]);
 $('nav').innerHTML=m.map(function(x){return '<button class="ni" data-tab="'+x[0]+'">'+ic(x[2])+' '+x[1]+'</button>'}).join('');
 show('app');go(m[0][0])}
function go(t){tab=t;document.querySelectorAll('.ni').forEach(function(b){b.classList.toggle('on',b.dataset.tab==t)});render(true)}

/* helpers for pages */
function sc(s){return['urgent','cancelled','expired'].indexOf(s)>-1?'u':['ready','confirmed','paid','completed','in stock','dispensed','available','active'].indexOf(s)>-1?'d':['pending','low','waiting','in progress'].indexOf(s)>-1?'':'i'}
function bd(s){return '<span class="bdg '+sc(s)+'">'+cap(s)+'</span>'}
function ab(a,id,i,c,t){return '<button class="btn '+(c||'bs')+' sm" data-act="'+a+'" data-id="'+id+'" title="'+(t||'')+'">'+ic(i)+'</button>'}
function head(t,i,x){return '<div class="sh"><h2>'+ic(i)+' '+t+'</h2><div class="ra">'+(x||'')+'</div></div>'}
function addb(id,t,i){return '<button class="btn bp" id="'+id+'">'+ic(i||'plus')+' '+t+'</button>'}
function tbl(h,r){return '<div class="card"><div class="tw"><table class="data"><thead><tr>'+h.map(function(x){return '<th>'+x+'</th>'}).join('')+'</tr></thead><tbody>'+(r.length?r.map(function(x){return '<tr>'+x.map(function(c){return '<td>'+c+'</td>'}).join('')+'</tr>'}).join(''):'<tr><td colspan="9"><div class="empty">Nothing here yet</div></td></tr>')+'</tbody></table></div></div>'}
function bar(b){var p=Math.round(b.used/b.capacity*100);return '<div class="br"><span>'+E(b.name)+'</span><div class="bb"><div class="bf'+(p>=85?' w':'')+'" style="width:'+p+'%"></div></div><b>'+b.used+'/'+b.capacity+'</b></div>'}
function opts(a,f){return a.map(f)}
function money(n){return '$'+Number(n).toFixed(2).replace(/\.00$/,'')}

/* modal + forms */
function openModal(h){$('mb').innerHTML=h;$('ov').classList.add('open')}
function closeModal(){$('ov').classList.remove('open')}
function fm(t,i,fs,okt,cb){
 openModal('<h3>'+ic(i)+' '+t+'</h3>'+fs.map(function(f){return '<div class="fg"><label>'+f[1]+'</label>'+(f[2]=='select'?'<select id="f_'+f[0]+'">'+(f[4]||[]).map(function(o){o=Array.isArray(o)?o:[o,o];return '<option value="'+E(o[0])+'"'+(o[0]==f[3]?' selected':'')+'>'+E(o[1])+'</option>'}).join('')+'</select>':f[2]=='area'?'<textarea id="f_'+f[0]+'">'+E(f[3]||'')+'</textarea>':'<input id="f_'+f[0]+'" type="'+(f[2]||'text')+'" value="'+E(f[3]==null?'':f[3])+'">')+'</div>'}).join('')+'<div class="ma"><button class="btn bs" id="mc">Cancel</button><button class="btn bp" id="ms">'+okt+'</button></div>');
 $('mc').onclick=closeModal;
 $('ms').onclick=async function(){var v={};fs.forEach(function(f){v[f[0]]=$('f_'+f[0]).value.trim()});try{await cb(v);closeModal()}catch(e){toast(e.message)}}}
function ask(msg,fn){openModal('<h3>'+ic('shield')+' Please confirm</h3><p style="font-size:.9rem;color:#3d5c4a">'+msg+'</p><div class="ma"><button class="btn bs" id="mc">Cancel</button><button class="btn bx" id="ms">Yes, continue</button></div>');$('mc').onclick=closeModal;$('ms').onclick=async function(){try{await fn();closeModal()}catch(e){toast(e.message)}}}
async function mut(m,u,b,msg){var r=await api(m,u,b);toast(msg);await render();return r}
function need(c,m){if(!c)throw new Error(m)}

/* pages */
function rDash(){
 var d=C.dashboard;
 return head('Welcome, '+E(U.name),'dash')+'<div class="sg">'+d.stats.map(function(x){return '<div class="stc"><div class="n">'+E(x[1])+'</div><div class="l">'+ic(x[2])+' '+x[0]+'</div></div>'}).join('')+'</div><div class="card"><h3>'+ic('bed')+' Bed occupancy</h3>'+C.wards.map(bar).join('')+'</div><div class="card"><h3>'+ic('clock')+' Recent activity</h3>'+(d.recent.length?d.recent.map(function(a){return '<div class="row"><div class="rm"><div class="rt">'+E(a.action)+'</div><div class="rs"><span>'+E(a.detail||'')+'</span><span>'+dt(a.created_at)+' UTC</span></div></div></div>'}).join(''):'<div class="empty">No activity yet</div>')+'</div>'}
function rPat(){
 var add=isr('admin','receptionist');
 return head(U.role=='nurse'?'Patient vitals':'Patients','user',add?addb('addp','Add patient'):'')+'<div class="tb"><div class="sbx">'+ic('search')+'<input id="pq" placeholder="Search name, phone or ID" value="'+E(pq)+'"></div><select class="fl" id="pf">'+['all','urgent','waiting','ready'].map(function(o){return '<option'+(o==pf?' selected':'')+' value="'+o+'">'+cap(o)+'</option>'}).join('')+'</select></div><div id="pl"></div>'}
function prow(p,mine){
 var a=ab('vp',p.id,'eye','bs','View history');
 if(isr('admin','nurse','doctor'))a+=ab('vt',p.id,'heart','bs','Record vitals');
 if(mine)a+=ab('np',p.id,'file','bs','Prescribe');
 else{a+=ab('tp',p.id,'swap','bs','Change status');if(isr('admin','receptionist'))a+=ab('ep',p.id,'edit','bs','Edit');if(U.role=='admin')a+=ab('dp',p.id,'trash','bx','Delete')}
 return '<div class="row"><div class="rav">'+ini(p.name)+'</div><div class="rm"><div class="rt">'+E(p.name)+'</div><div class="rs"><span>'+pc(p.id)+'</span>'+(p.age!=null?'<span>'+p.age+' yrs</span>':'')+'<span>'+E(p.vitals||'No vitals yet')+'</span><span>'+E(p.doctor_name||'Unassigned')+'</span>'+(p.ward_name?'<span>'+E(p.ward_name)+'</span>':'')+'</div></div>'+bd(p.status)+'<div class="ra">'+a+'</div></div>'}
function paintP(){
 var q=pq.toLowerCase(),a=C.patients.filter(function(p){return(pf=='all'||p.status==pf)&&(p.name.toLowerCase().indexOf(q)>-1||pc(p.id).toLowerCase().indexOf(q)>-1||(p.phone||'').indexOf(q)>-1)});
 $('pl').innerHTML=a.length?a.map(function(p){return prow(p,false)}).join(''):'<div class="empty">No patients found</div>'}
function rMyp(){return head('My patients','user','<span class="badge">'+C.patients.length+' assigned</span>')+(C.patients.length?C.patients.map(function(p){return prow(p,true)}).join(''):'<div class="empty">No patients assigned to you</div>')}
function rApp(){
 var add=isr('admin','receptionist');
 return head('Appointments','cal',add?addb('adda','New appointment'):'')+tbl(['Date','Time','Patient','Doctor','Department','Status',''],C.appointments.map(function(x){return [x.date,x.time,E(x.patient_name),E(x.doctor_name),E(x.dept||'-'),bd(x.status),ab('ca',x.id,'swap','bs','Next status')+(x.status!='cancelled'?' '+ab('xa',x.id,'x','bs','Cancel'):'')+(add?' '+ab('da',x.id,'trash','bx','Delete'):'')]}))}
function rBeds(){
 var can=isr('admin','nurse');
 return head('Beds and wards','bed',U.role=='admin'?addb('addw','New ward'):'')+'<div class="card"><h3>'+ic('bed')+' Occupancy</h3>'+C.wards.map(function(b){return bar(b)+(can?'<div class="ra" style="margin:-4px 0 14px"><button class="btn bs sm" data-act="admit" data-id="'+b.id+'">'+ic('plus')+' Admit</button><button class="btn bs sm" data-act="disch" data-id="'+b.id+'">'+ic('minus')+' Discharge</button></div>':'')}).join('')+'</div><div class="card"><h3>Admitted patients</h3>'+(C.patients.filter(function(p){return p.ward_id}).map(function(p){return '<div class="br"><span>'+E(p.name)+'</span><span class="badge">'+E(p.ward_name)+'</span></div>'}).join('')||'<div class="empty">No admitted patients</div>')+'</div>'}
function rBill(){
 var tot=0,pen=0;C.invoices.forEach(function(i){tot+=i.amount;if(i.status!='paid')pen+=i.amount});
 return head('Billing','file',addb('addi','New invoice')+addb('expcsv','Export CSV','down'))+'<div class="sg"><div class="stc"><div class="n">'+money(tot)+'</div><div class="l">Total billed</div></div><div class="stc"><div class="n">'+money(pen)+'</div><div class="l">Pending</div></div></div>'+tbl(['Invoice','Patient','Items','Amount','Status',''],C.invoices.map(function(i){return [i.number,E(i.patient_name),i.items.map(function(x){return E(x.desc)}).join(', '),money(i.amount),bd(i.status)+(i.method?' <small>'+i.method+'</small>':''),(i.status!='paid'?ab('pay',i.id,'check','bs','Record payment')+' ':'')+(U.role=='admin'?ab('di',i.id,'trash','bx','Delete'):'')]}))}
function rInv(){
 return head('Medicine stock','pill',addb('addm','Add medicine'))+tbl(['Medicine','Qty','Unit','Price','Expiry','Status',''],C.medicines.map(function(m){return [E(m.name),m.qty,E(m.unit),money(m.price),m.expiry||'-',bd(m.expired?'expired':m.low?'low':'in stock'),ab('rs',m.id,'plus','bs','Add 10')+' '+ab('us',m.id,'minus','bs','Remove 1')+' '+ab('dm',m.id,'trash','bx','Delete')]}))}
function rLab(){
 var can=isr('admin','lab');
 return head('Lab tests','flask',isr('admin','doctor','lab')?addb('addl','New test'):'')+tbl(['ID','Patient','Test','Result','Status',''],C.lab.map(function(l){return [l.number,E(l.patient_name),E(l.test),E(l.result||'-'),bd(l.status),(can?ab('el',l.id,'edit','bs','Enter result')+' ':'')+(U.role=='admin'?ab('dl',l.id,'trash','bx','Delete'):'')]}))}
function rRx(){
 return head('Prescriptions','file',U.role=='doctor'?addb('addr','New prescription'):'')+tbl(['ID','Patient','Doctor','Medicines','Status',''],C.prescriptions.map(function(r){return ['RX-'+(1000+r.id),E(r.patient_name),E(r.doctor_name),r.items.map(function(i){return E(i.drug)+' x'+i.qty+' ('+E(i.dose)+')'}).join('<br>'),bd(r.status),(isr('pharmacist','admin')&&r.status=='pending'?'<button class="btn bp sm" data-act="disp" data-id="'+r.id+'">Dispense</button> ':'')+(isr('doctor','admin')&&r.status=='pending'?ab('xr',r.id,'x','bs','Cancel'):'')]}))}
function rStaff(){
 return head('Staff','users',addb('addu','Add staff'))+'<div class="card">'+C.users.map(function(u){return '<div class="row"><div class="rav">'+ini(u.name)+'</div><div class="rm"><div class="rt">'+E(u.name)+'</div><div class="rs"><span>'+E(u.username)+'</span><span>'+ROLES[u.role]+'</span>'+(u.role=='doctor'?'<span>'+E(u.specialty||'')+' / '+u.availability+'</span>':'')+'</div></div>'+bd(u.active?'active':'disabled')+'<div class="ra">'+(u.role=='doctor'?ab('av',u.id,'swap','bs','Change availability'):'')+ab('rpw',u.id,'key','bs','Set new password')+(u.id!=U.id?ab('ua',u.id,u.active?'x':'check','bs',u.active?'Disable':'Enable'):'')+'</div></div>'}).join('')+'</div>'}
function rTask(){
 return head('My tasks','tasks',addb('addt','Add task'))+'<div class="card">'+(C.tasks.length?C.tasks.map(function(t){return '<div class="row"><div class="rav">'+ic(t.done?'check':'clock')+'</div><div class="rm"><div class="rt" style="'+(t.done?'text-decoration:line-through;color:#9ab5a6':'')+'">'+E(t.text)+'</div>'+(U.role=='admin'?'<div class="rs"><span>'+E(t.assignee)+'</span></div>':'')+'</div>'+ab('tt',t.id,'check','bs','Done or reopen')+ab('dt',t.id,'trash','bx','Delete')+'</div>'}).join(''):'<div class="empty">No tasks</div>')+'</div>'}
function rAudit(){return head('Audit log','list')+tbl(['Time (UTC)','User','Action','Detail'],C.audit.map(function(a){return [dt(a.created_at),E(a.user),E(a.action),E(a.detail||'')]}))}
function rProf(){return head('My account','shield')+'<div class="card" style="line-height:2"><div><b>Name:</b> '+E(U.name)+'</div><div><b>Username:</b> '+E(U.username)+'</div><div><b>Role:</b> '+ROLES[U.role]+'</div><div><b>Email:</b> '+E(U.email||'-')+'</div></div><button class="btn bp" id="chpw">'+ic('key')+' Change password</button>'}
var R={dashboard:rDash,patients:rPat,myp:rMyp,appointments:rApp,beds:rBeds,billing:rBill,inventory:rInv,lab:rLab,rx:rRx,staff:rStaff,tasks:rTask,audit:rAudit,profile:rProf};
async function render(load){
 if(!U)return;var t=tab;
 if(load)$('ct').innerHTML='<div class="empty">Loading...</div>';
 try{var ks=NEED[t],rs=await Promise.all(ks.map(function(k){return api('GET','/'+k+(k=='patients'&&t=='myp'?'?mine=true':''))}));
  if(t!=tab)return;ks.forEach(function(k,i){C[k]=rs[i]})}catch(e){if(U){$('ct').innerHTML='<div class="empty">Could not load: '+E(e.message)+'</div>'}return}
 $('ct').innerHTML=R[t]();if(t=='patients')paintP()}

/* events */
document.addEventListener('click',async function(e){
 if(e.target==$('ov'))closeModal();
 var n=e.target.closest('.ni');if(n)return go(n.dataset.tab);
 var b=e.target.closest('button[id]');if(b&&ADD[b.id])return run(ADD[b.id]);
 var bt=e.target.closest('[data-act]');if(bt&&ACT[bt.dataset.act])run(function(){return ACT[bt.dataset.act](bt.dataset.id)})});
async function run(f){try{await f()}catch(e){toast(e.message)}}
document.addEventListener('input',function(e){if(e.target.id=='pq'){pq=e.target.value;paintP()}});
document.addEventListener('change',function(e){if(e.target.id=='pf'){pf=e.target.value;paintP()}});
document.addEventListener('keydown',function(e){if(e.key=='Escape')closeModal()});
function today(){return new Date().toISOString().slice(0,10)}
function ptForm(p){
 var dr=[['','Unassigned']].concat(C.doctors.map(function(d){return [d.id,d.name]}));
 fm(p?'Edit patient':'Add patient',p?'edit':'userplus',[['name','Name','text',p&&p.name],['age','Age','number',p&&p.age],['gender','Gender','select',p&&p.gender,[['','Not set'],'Male','Female','Other']],['phone','Phone','text',p&&p.phone],['doctor_id','Doctor','select',p&&p.doctor_id,dr],['dept','Department','text',p&&p.dept],['status','Status','select',p?p.status:'waiting',['waiting','urgent','ready']]],p?'Save':'Add',function(v){
  need(v.name,'Enter patient name');
  var b={name:v.name,age:v.age?+v.age:null,gender:v.gender||null,phone:v.phone||null,doctor_id:v.doctor_id?+v.doctor_id:null,dept:v.dept||null,status:v.status};
  return p?mut('PATCH','/patients/'+p.id,b,'Patient updated'):mut('POST','/patients',b,'Patient added')})}
function rxForm(pid){
 need(C.medicines&&C.medicines.length,'No medicines in pharmacy stock yet');
 fm('New prescription','file',[['patient_id','Patient','select',pid,C.patients.map(function(p){return [p.id,p.name]})],['drug','Medicine','select','',C.medicines.map(function(m){return m.name})],['qty','Quantity','number','10'],['dose','Dose and duration','text','1 tab, 3 times a day']],'Send to pharmacy',function(v){
  return mut('POST','/prescriptions',{patient_id:+v.patient_id,items:[{drug:v.drug,qty:+v.qty||1,dose:v.dose||'As directed'}]},'Prescription sent')})}
function pickPat(a){return a.map(function(p){return [p.id,p.name]})}
var ADD={
 addp:function(){ptForm(null)},
 adda:function(){need(C.patients.length&&C.doctors.length,'Add a patient and a doctor first');
  fm('New appointment','cal',[['patient_id','Patient','select','',pickPat(C.patients)],['doctor_id','Doctor','select','',pickPat(C.doctors)],['date','Date','date',today()],['time','Time','time','10:00'],['dept','Department','text','']],'Book',function(v){
   need(v.time,'Choose a time');return mut('POST','/appointments',{patient_id:+v.patient_id,doctor_id:+v.doctor_id,date:v.date,time:v.time,dept:v.dept||null},'Appointment booked')})},
 addw:function(){fm('New ward','bed',[['name','Ward name'],['capacity','Beds','number','10']],'Create',function(v){need(v.name,'Enter ward name');return mut('POST','/wards',{name:v.name,capacity:+v.capacity},'Ward created')})},
 addi:function(){need(C.patients.length,'Add a patient first');
  fm('New invoice','file',[['patient_id','Patient','select','',pickPat(C.patients)],['d1','Item 1'],['a1','Amount','number'],['d2','Item 2 (optional)'],['a2','Amount','number']],'Create',function(v){
   var it=[];if(v.d1&&+v.a1>0)it.push({desc:v.d1,amount:+v.a1});if(v.d2&&+v.a2>0)it.push({desc:v.d2,amount:+v.a2});
   need(it.length,'Enter at least one item with an amount');return mut('POST','/invoices',{patient_id:+v.patient_id,items:it},'Invoice created')})},
 expcsv:async function(){var r=await fetch('/api/invoices/export.csv',{headers:{Authorization:'Bearer '+T}});need(r.ok,'Export failed');var bl=await r.blob(),a=document.createElement('a');a.href=URL.createObjectURL(bl);a.download='invoices.csv';document.body.appendChild(a);a.click();a.remove();toast('Invoices exported')},
 addm:function(){fm('Add medicine','pill',[['name','Name'],['qty','Quantity','number','20'],['unit','Unit','text','tabs'],['price','Price per unit','number','1'],['reorder_level','Low stock alert at','number','10'],['expiry','Expiry date','date']],'Add',function(v){need(v.name,'Enter medicine name');return mut('POST','/medicines',{name:v.name,qty:+v.qty||0,unit:v.unit||'tabs',price:+v.price||0,reorder_level:+v.reorder_level||0,expiry:v.expiry||null},'Medicine added')})},
 addl:function(){need(C.patients.length,'Add a patient first');fm('New lab test','flask',[['patient_id','Patient','select','',pickPat(C.patients)],['test','Test','text','']],'Order',function(v){need(v.test,'Enter test name');return mut('POST','/lab',{patient_id:+v.patient_id,test:v.test},'Lab test ordered')})},
 addr:function(){rxForm('')},
 addu:function(){fm('Add staff','userplus',[['name','Full name'],['username','Username'],['email','Email','email'],['role','Role','select','nurse',Object.keys(ROLES).map(function(k){return [k,ROLES[k]]})],['specialty','Specialty (doctors)'],['password','Password (6+ characters)','password']],'Create account',function(v){need(v.name&&v.username&&v.password,'Name, username and password are required');return mut('POST','/users',{name:v.name,username:v.username,email:v.email||null,role:v.role,specialty:v.specialty||null,password:v.password},'Account created')})},
 addt:function(){fm('Add task','tasks',[['text','Task']],'Add',function(v){need(v.text,'Enter task');return mut('POST','/tasks',{text:v.text},'Task added')})},
 chpw:function(){fm('Change password','key',[['cur','Current password','password'],['nw','New password','password'],['cf','Confirm new password','password']],'Update',function(v){need(v.nw==v.cf,'New passwords do not match');return api('POST','/auth/change-password',{current_password:v.cur,new_password:v.nw}).then(function(){toast('Password changed')})})}};
var ACT={
 tp:function(i){var p=by(C.patients,i);return mut('PATCH','/patients/'+i,{status:nx(['waiting','urgent','ready'],p.status)},p.name+' status updated')},
 ep:function(i){ptForm(by(C.patients,i))},
 dp:function(i){ask('Delete this patient record? This cannot be undone.',function(){return mut('DELETE','/patients/'+i,null,'Patient deleted')})},
 vt:function(i){fm('Record vitals','heart',[['temp','Temperature (C)','number'],['pulse','Pulse (bpm)','number'],['bp','Blood pressure (e.g. 120/80)'],['spo2','SpO2 (%)','number']],'Save',function(v){return mut('POST','/patients/'+i+'/vitals',{temp:v.temp?+v.temp:null,pulse:v.pulse?+v.pulse:null,bp:v.bp||null,spo2:v.spo2?+v.spo2:null},'Vitals saved')})},
 vp:async function(i){var p=by(C.patients,i),h=await api('GET','/patients/'+i+'/vitals');
  openModal('<h3>'+ic('user')+' '+E(p.name)+'</h3><div class="card" style="line-height:1.9;font-size:.9rem"><div><b>ID:</b> '+pc(p.id)+'</div><div><b>Status:</b> '+cap(p.status)+'</div><div><b>Doctor:</b> '+E(p.doctor_name||'-')+'</div><div><b>Department:</b> '+E(p.dept||'-')+'</div><div><b>Phone:</b> '+E(p.phone||'-')+'</div><div><b>Ward:</b> '+E(p.ward_name||'Not admitted')+'</div></div><div class="card"><h3>Vitals history</h3>'+(h.length?h.map(function(v){return '<div class="br"><span>'+[v.temp&&v.temp+' C',v.pulse&&v.pulse+' bpm',v.bp,v.spo2&&'SpO2 '+v.spo2+'%'].filter(Boolean).join(', ')+'</span><small>'+dt(v.created_at)+' by '+E(v.recorded_by)+'</small></div>'}).join(''):'<div class="empty">No readings yet</div>')+'</div><div class="ma"><button class="btn bs" id="mc">Close</button></div>');$('mc').onclick=closeModal},
 np:function(i){rxForm(+i)},
 ca:function(i){var a=by(C.appointments,i);return mut('PATCH','/appointments/'+i+'/status',{status:nx(['pending','confirmed','checked in','completed'],a.status=='cancelled'?'pending':a.status)},'Appointment updated')},
 xa:function(i){return mut('PATCH','/appointments/'+i+'/status',{status:'cancelled'},'Appointment cancelled')},
 da:function(i){ask('Delete this appointment?',function(){return mut('DELETE','/appointments/'+i,null,'Appointment deleted')})},
 pay:function(i){var m=['cash','card','upi','insurance'];fm('Record payment','file',[['method','Payment method','select','cash',m]],'Mark paid',function(v){return mut('POST','/invoices/'+i+'/pay',{method:v.method},'Payment recorded')})},
 di:function(i){ask('Delete this invoice?',function(){return mut('DELETE','/invoices/'+i,null,'Invoice deleted')})},
 rs:function(i){return mut('POST','/medicines/'+i+'/stock',{delta:10},'Added 10 to stock')},
 us:function(i){return mut('POST','/medicines/'+i+'/stock',{delta:-1},'Removed 1 from stock')},
 dm:function(i){ask('Remove this medicine from the stock list?',function(){return mut('DELETE','/medicines/'+i,null,'Medicine removed')})},
 el:function(i){var l=by(C.lab,i);fm('Lab result','flask',[['result','Result','area',l.result],['status','Status','select',l.status,['pending','in progress','completed']]],'Save',function(v){return mut('PATCH','/lab/'+i,{result:v.result||null,status:v.status},'Lab result saved')})},
 dl:function(i){ask('Delete this lab test?',function(){return mut('DELETE','/lab/'+i,null,'Lab test deleted')})},
 disp:function(i){return mut('POST','/prescriptions/'+i+'/dispense',null,'Dispensed and stock updated')},
 xr:function(i){return mut('POST','/prescriptions/'+i+'/cancel',null,'Prescription cancelled')},
 ua:function(i){var u=by(C.users,i);return mut('PATCH','/users/'+i,{active:!u.active},u.active?'Account disabled':'Account enabled')},
 rpw:function(i){fm('Set new password','key',[['password','New password (6+ characters)','password']],'Update',function(v){need(v.password.length>=6,'Use 6 or more characters');return mut('PATCH','/users/'+i,{password:v.password},'Password updated')})},
 av:function(i){var u=by(C.users,i);return mut('PATCH','/doctors/'+i+'/availability',{availability:nx(['available','rounds','in surgery','off duty'],u.availability)},'Availability updated')},
 tt:function(i){return mut('POST','/tasks/'+i+'/toggle',null,'Task updated')},
 dt:function(i){return mut('DELETE','/tasks/'+i,null,'Task removed')},
 admit:function(i){var free=C.patients.filter(function(p){return!p.ward_id});need(free.length,'No patients waiting for a bed');fm('Admit patient','bed',[['pid','Patient','select','',pickPat(free)]],'Admit',function(v){return mut('POST','/wards/'+i+'/admit',{patient_id:+v.pid},'Patient admitted')})},
 disch:function(i){var inw=C.patients.filter(function(p){return p.ward_id==i});need(inw.length,'No patients in this ward');fm('Discharge patient','bed',[['pid','Patient','select','',pickPat(inw)]],'Discharge',function(v){return mut('POST','/wards/discharge/'+v.pid,null,'Patient discharged')})}};
boot();
