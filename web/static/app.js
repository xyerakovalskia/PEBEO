'use strict'
const $ = (q,base=document)=>base.querySelector(q)
const main = $('#main'), dialog = $('dialog'), popup = $('#popup')
const icon=(id,size=19)=>`<svg class="ico" width="${size}" height="${size}" aria-hidden="true"><use href="/static/icons.svg#${id}"/></svg>`
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const button=(action,content,cls='',label='')=>`<button type="button" data-act="${action}" class="${cls}" ${label?`title="${esc(label)}" aria-label="${esc(label)}"`:''}>${content}</button>`
const ib=(act,i,label)=>button(act,icon(i),'round',label)
const pad=x=>String(x).padStart(2,'0')
const iso=d=>`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`
const at=s=>new Date(s+'T12:00:00')
const plus=(s,n)=>{const d=at(s); d.setDate(d.getDate()+n);return iso(d)}
const weekday=s=>(at(s).getDay()+6)%7
const fmt=(s,opts={day:'numeric',month:'long',year:'numeric'})=>at(s).toLocaleDateString('id-ID',opts)
const shortDate=s=>fmt(s,{day:'numeric',month:'short'})
const first=s=>s.slice(0,8)+'01'
const views={beranda:['layout-dashboard','Beranda'],jadwal:['calendar-range','Jadwal'],tugas:['list-checks','Tugas'],kalender:['calendar-days','Kalender']}
let today=iso(new Date()), selected=today, month=first(today), filter='aktif', dayFilter='semua', query='', data, page, working=false,toastTimer
function toast(msg){
  $('#message').textContent=msg
  $('#message').hidden=false
  clearTimeout(toastTimer)
  toastTimer=setTimeout(()=>$('#message').hidden=true,3200)
}
async function api(route,body={},method='POST'){
  const r=await fetch('/api/'+route,{method,headers:{'Content-Type':'application/json','X-Agenda':'1'},body:JSON.stringify(body)})
  const a=await r.json().catch(()=>({error:'Server belum siap. Coba muat ulang halaman.'}))
  if(!r.ok)throw Error(a.error||'Permintaan gagal. Coba lagi.')
  return a
}
function header(){
  const theme=document.documentElement.dataset.theme
  $('#nav').innerHTML=Object.entries(views).map(([k,[i,s]])=>`<a href="#${k}" ${page===k?'aria-current="page"':''}>${icon(i)}${s}</a>`).join('')
  $('#account').innerHTML=ib('theme',theme==='dark'?'sun':'moon',theme==='dark'?'Mode terang':'Mode gelap')+
    '<span class="divider"></span>'+(!data.pengguna?button('masuk','Masuk','login'):'')+
    button('profile',`<img class="avatar" src="/static/avatar.svg" alt=""><span class="uname">${data.pengguna?esc(data.nama.split(' ')[0]):"Demo"}</span>${icon('chevron-down',15)}`,'profile','Menu akun')
}
function classes(s){
  return data.jadwal.filter(j=>j.hari===data.hari[weekday(s)]).sort((a,b)=>a.mulai.localeCompare(b.mulai))
}
function tasks(){
  return [...data.tugas].sort((a,b)=>a.selesai-b.selesai || a.tenggat.localeCompare(b.tenggat) || a.id-b.id)
}
function hero(){
  const count=classes(today).length,n=data.tugas.filter(t=>!t.selesai).length
  const summary=(count?`Ada <b>${count} kelas</b> hari ini`:'Hari ini tidak ada kelas')+
    (n?` dan <b>${n} tugas aktif</b> untukmu.`:'. Semua tugas sudah beres!')
  return `<section class="hero">
    <div class="greeting"><div class="date">${icon('calendar-days',17)}${fmt(today,{weekday:'long',day:'numeric',month:'long',year:'numeric'})}</div>
    <h1>Halo, ${esc(data.nama.split(' ')[0])}! <span class="wave">👋</span></h1>
    <p>${!count&&!data.tugas.length?'Mulai dengan menambahkan kelas atau tugas pertamamu.':summary}</p>
    ${button('add',icon('plus',20)+'Tambah agenda','primary')}</div>
  </section>`
}
const courseIcons=[[/pemrogram|program|^pbo$|struktur data/i,'code-xml',0],[/basis data/i,'database',1],[/jaringan/i,'network',2],[/kalkulus/i,'calculator',3],[/bahasa/i,'languages',4],[/interaksi/i,'palette',5],[/sistem/i,'laptop',2]]
function course(mk){
  const [,i,c]=courseIcons.find(([rx])=>rx.test(mk))||[null,'book-open',mk.length%6]
  return `<span class="subject c${c}">${icon(i,23)}</span>`
}
const more=(k,x)=>button(`more:${k}:${x.id}`,icon('ellipsis-vertical',19),'round more','Pilihan '+(x.judul||x.mk))
function classRow(j){
  return `<div class="row classrow">
    <div class="time"><strong>${j.mulai}</strong><small>${j.akhir}</small></div>
    ${course(j.mk)}
    <button class="info" data-act="edit:jadwal:${j.id}"><strong>${esc(j.mk)}</strong><small>${icon('map-pin',14)}${esc(j.ruang)}</small></button>
    ${more('jadwal',j)}</div>`
}
function due(t){
  const d=t.tenggat,done=t.selesai
  const label=done?'Selesai':d<today?'Terlambat':d===today?'Hari ini':d===plus(today,1)?'Besok':shortDate(d)
  return `<span class="due ${done?'ok':d<=today?'urgent':d===plus(today,1)?'soon':''}" title="${fmt(d)}">${label}</span>`
}
function taskRow(t){
  return `<div class="row taskrow ${t.selesai?'done':''}">
    <input type="checkbox" data-task="${t.id}" ${t.selesai?'checked':''} aria-label="${t.selesai?'Buka kembali':'Selesaikan'} ${esc(t.judul)}">
    <button class="info" data-act="edit:tugas:${t.id}"><strong>${esc(t.judul)}</strong><small>${esc(t.mk)}</small></button>${due(t)}${more('tugas',t)}</div>`
}
function empty(k,msg){
  const isClass=k==='jadwal'
  return `<div class="empty">${icon(isClass?'calendar-check2':'check-circle2',30)}<strong>${msg}</strong>${button('new:'+k,icon('plus',16)+'Tambah '+k,'textlink')}</div>`
}
function heading(i,t,k){
  return `<div class="cardhead"><h2>${icon(i,22)}${t}</h2><a class="textlink" href="#${k}">Lihat semua ${icon('arrow-right',16)}</a></div>`
}
function week(){
  const monday=plus(selected,-weekday(selected))
  return `<div class="week">${data.hari.map((h,i)=>{
    const d=plus(monday,i)
    return button('day:'+d,`<span>${h.slice(0,3)}</span><b>${at(d).getDate()}</b><i></i>`,
      `${selected===d?'selected':''} ${d===today?'today':''} ${classes(d).length?'has':''}`,h+', '+fmt(d))
  }).join('')}</div>`
}
function progress(){
  const n=data.tugas.length, completed=data.tugas.filter(t=>t.selesai).length, pct=n?Math.round(completed*100/n):0
  return `<div class="progress"><div><span><b>${completed} dari ${n}</b> tugas selesai</span><strong>${pct}%</strong></div>
    <progress max="100" value="${pct}" aria-label="Progres tugas"></progress></div>`
}
function home(){
  const js=classes(selected),ts=tasks().filter(t=>!t.selesai)
  return hero()+`<div class="grid">
    <section class="card">${heading('calendar-days','Jadwal kuliah','jadwal')}${week()}
    ${js.map(classRow).join('')||empty('jadwal','Tidak ada kelas hari '+data.hari[weekday(selected)])}</section>
    <section class="card">${heading('list-checks','Daftar tugas','tugas')}${progress()}
    ${ts.slice(0,4).map(taskRow).join('')||empty('tugas',data.tugas.length?'Semua tugas sudah selesai!':'Belum ada tugas aktif')}
    ${ts.length>4?`<a class="textlink rest" href="#tugas">Lihat ${ts.length-4} tugas lainnya ${icon('arrow-right',16)}</a>`:''}</section>
  </div>`
}
function pageHead(title,desc,k){
  return `<div class="pageHead"><div><h1>${title}</h1><p>${desc}</p></div>${button(k?'new:'+k:'add',icon('plus')+'Tambah '+(k||'agenda'),'primary')}</div>`
}
function schedule(){
  const list=data.hari.map((h,i)=>{
    const js=classes(plus(today,i-weekday(today)))
    if(dayFilter!=='semua'&&dayFilter!==h||!js.length)return ''
    return `<section class="card"><div class="cardhead"><h2>${h}</h2><small>${js.length} kelas</small></div>${js.map(classRow).join('')}</section>`
  }).join('')
  return pageHead('Jadwal kuliah','Kelas berulang setiap minggu. Jam mengikuti waktu lokal.','jadwal')+
    `<div class="tabs">${['semua',...data.hari].map(h=>button('filterday:'+h,h==='semua'?'Semua':h,h===dayFilter?'chosen':'')).join('')}</div>
    <div class="grid schedule">${list||`<section class="card">${empty('jadwal','Belum ada kelas untuk pilihan ini')}</section>`}</div>`
}
function taskList(){
  const list=tasks().filter(t=> (filter==='semua'||(filter==='selesai'?t.selesai:!t.selesai&&(filter!=='terlambat'||t.tenggat<today)))&&(t.judul+' '+t.mk).toLowerCase().includes(query.toLowerCase().trim()))
  return list.map(taskRow).join('')||empty('tugas',query?'Tugas tidak ditemukan':'Tidak ada tugas di sini')
}
function taskPage(){
  return pageHead('Daftar tugas','Urut berdasarkan tenggat terdekat. Centang tugas yang sudah selesai.','tugas')+
    `<div class="tools"><div class="tabs">${['aktif','terlambat','selesai','semua'].map(k=>button('filter:'+k,k[0].toUpperCase()+k.slice(1),k===filter?'chosen':'')).join('')}</div>
    <label class="search">${icon('search')}<input type="search" id="query" aria-label="Cari tugas" placeholder="Cari tugas atau mata kuliah" value="${esc(query)}"></label></div>
    <section class="card tasklist">${progress()}<div id="results">${taskList()}</div></section>`
}
function calendar(){
  const start=plus(month,-weekday(month)),js=classes(selected),ts=tasks().filter(t=>t.tenggat===selected)
  let cells=data.hari.map(h=>`<small>${h.slice(0,3)}</small>`).join('')
  for(let i=0;i<42;i++){
    const day=plus(start,i),n=classes(day).length,m=data.tugas.filter(t=>t.tenggat===day&&!t.selesai).length
    cells+=button('date:'+day,`<b>${at(day).getDate()}</b><span>${n?'<i></i>':''}${m?'<i class="orange"></i>':''}</span>`,
      [day===selected?'selected':'',day===today?'today':'',first(day)!==month?'outside':''].join(' '),`${fmt(day)}, ${n} kelas, ${m} tugas aktif`)
  }
  return pageHead('Kalender','Pilih tanggal untuk melihat kelas dan tenggat tugas.')+`<div class="grid">
    <section class="card calendar"><div class="cardhead"><h2>${fmt(month,{month:'long',year:'numeric'})}</h2><div class="monthNav">${ib('month:-1','chevron-left','Bulan lalu')}${button('today','Hari ini','textlink')}${ib('month:1','chevron-right','Bulan depan')}</div></div>
    <div class="dates">${cells}</div><div class="legend"><i></i> Kelas <i class="orange"></i> Tenggat tugas aktif</div></section>
    <section class="card"><h2>${data.hari[weekday(selected)]}, ${fmt(selected)}</h2>
    <h3>Kelas</h3>${js.map(classRow).join('')||'<p>Tidak ada kelas.</p>'}<h3>Tenggat tugas</h3>${ts.map(taskRow).join('')||'<p>Tidak ada tenggat tugas.</p>'}</section></div>`
}
function render(){
  if(!data)return
  page=Object.hasOwn(views,location.hash.slice(1))?location.hash.slice(1):'beranda'
  header()
  main.innerHTML=({beranda:home,jadwal:schedule,tugas:taskPage,kalender:calendar})[page]()+
    (!data.pengguna?`<aside>Mode demo <span>Gunakan akun pribadi untuk menyimpan agendamu.</span>${button('daftar','Buat akun pribadi '+icon('arrow-right',15),'textlink')}</aside>`:'')
  document.title=views[page][1]+' · Agenda Maba'
}

function modal(title,content){
  dialog.innerHTML=`<div class="cardhead"><h2 id="dialogtitle">${title}</h2>${ib('close','x','Tutup')}</div>${content}`
  if(!dialog.open) dialog.showModal()
  $('input:not([type=hidden])',dialog)?.focus()
}
function popupAt(btn,html){
  popup.scrollOrigin=window.scrollY
  popup.innerHTML=html
  popup.hidden=false
  const b=btn.getBoundingClientRect()
  popup.style.left=Math.max(10,Math.min(b.right-popup.offsetWidth,innerWidth-popup.offsetWidth-12))+'px'
  popup.style.top=(b.bottom+popup.offsetHeight+16>innerHeight?Math.max(8,b.top-popup.offsetHeight-8):b.bottom+8)+'px'
  $('button',popup)?.focus({preventScroll:true})
}
const formError='<p role="alert" class="error" hidden></p>'
const controls=(text,kind='primary')=>`${formError}<div class="buttons">${button('close','Batal','secondary')}<button class="${kind}" type="submit">${text}</button></div>`
function auth(create){
  const title=create?'Buat akun':'Masuk'
  modal(title,`<p>${create?'Agendamu mulai kosong. Data contoh tetap di mode demo.':'Masuk untuk membuka agenda pribadimu.'}</p>
    <form data-route="${create?'daftar':'masuk'}">
      ${create?'<label>Nama panggilan<input name="nama" required maxlength="45" autocomplete="nickname" placeholder="Nama kamu"></label>':''}
      <label>Username<input name="pengguna" required autocomplete="username" maxlength="32" minlength="3" placeholder="Contoh: raka23" autocapitalize="none"></label>
      <label>Password<div class="password"><input type="password" name="sandi" required autocomplete="${create?'new':'current'}-password" minlength="8" maxlength="128" placeholder="Minimal 8 karakter">${ib('show','eye','Tampilkan password')}</div></label>
      ${create?'<label>Konfirmasi password<input type="password" name="ulang" required autocomplete="new-password" placeholder="Ulangi password"></label>':''}
      ${formError}<button type="submit" class="primary full">${title}</button>
      <div class="switch">${create?'Sudah punya akun?':'Belum punya akun?'} ${button(create?'masuk':'daftar',create?'Masuk':'Buat akun','textlink')}</div>
    </form>`)
}
function editor(k,id){
  const x=data[k].find(r=>r.id===id)||{},j=k==='jadwal',d=page==='jadwal'&&dayFilter!=='semua'?dayFilter:data.hari[weekday(selected)]
  const subjects=[...new Set([...data.jadwal,...data.tugas].map(r=>r.mk))]
  modal((id?'Edit ':'Tambah ')+(j?'jadwal kuliah':'tugas'),`<form data-route="${k}" data-id="${id||''}">
    ${!id?`<div class="tabs wide">${button('new:jadwal',icon('calendar-days')+'Jadwal',j?'chosen':'')}${button('new:tugas',icon('list-checks')+'Tugas',j?'':'chosen')}</div>`:''}
    ${!j?`<label>Judul tugas<input required name="judul" maxlength="110" placeholder="Contoh: Latihan integral" value="${esc(x.judul||'')}"></label>`:''}
    <label>Mata kuliah<input required list="courses" name="mk" maxlength="80" placeholder="Contoh: Kalkulus" value="${esc(x.mk||'')}"></label>
    <datalist id="courses">${subjects.map(m=>`<option value="${esc(m)}"></option>`).join('')}</datalist>
    ${j?`<label>Hari<select name="hari">${data.hari.map(h=>`<option ${h===(x.hari||d)?'selected':''}>${h}</option>`).join('')}</select></label>
      <div class="pair"><label>Jam mulai<input type="time" name="mulai" value="${x.mulai||'08:00'}" required></label>
      <label>Jam selesai<input type="time" name="akhir" required value="${x.akhir||'09:40'}"></label></div>
      <label>Ruang<input required maxlength="45" name="ruang" value="${esc(x.ruang||'')}" placeholder="Contoh: B-101"></label>
      <small>Jadwal ini berulang setiap minggu.</small>`:
      `<label>Tanggal tenggat<input required type="date" min="0001-01-01" max="9999-12-31" name="tenggat" value="${x.tenggat||(page==='kalender'?selected:today)}"></label>`}
    ${controls(id?'Simpan perubahan':'Simpan '+k)}
  </form>`)
}
function bringIntoView(k,body){
  if(k==='jadwal'){
    selected=plus(selected,data.hari.indexOf(body.hari)-weekday(selected))
    if(page==='jadwal'&&dayFilter!=='semua')dayFilter=body.hari
  }else if(k==='tugas'){
    if(page==='kalender')selected=body.tenggat
    if(page==='tugas'){filter='semua';query=''}
  }else{selected=today;filter='aktif';dayFilter='semua';query=''}
  month=first(selected)
}
dialog.addEventListener('submit',async e=>{
  e.preventDefault()
  if(working)return
  const f=e.target,btn=$('[type=submit]',f),err=$('.error',f)
  const {route,id,remove}=f.dataset,body=Object.fromEntries(new FormData(f))
  try{
    working=btn.disabled=true
    err.hidden=true
    if(route==='daftar'&&body.sandi!==body.ulang)throw Error('Konfirmasi password belum sama.')
    data=await api(route+(id?'/'+id:''),body,remove?'DELETE':id?'PUT':'POST')
    if(!remove)bringIntoView(route,body)
    const login=route==='daftar'||route==='masuk'
    if(login)location.hash='beranda'
    dialog.close()
    render()
    toast(login?(route==='masuk'?'Berhasil masuk':'Akun berhasil dibuat'):remove?'Agenda dihapus':id?'Perubahan tersimpan':route==='tugas'?'Tugas tersimpan':'Jadwal tersimpan')
  }catch(ex){err.hidden=false;err.textContent=ex.message}
  finally{working=btn.disabled=false}
})
async function action(act,btn){
  const [cmd,k,key]=act.split(':'),id=Number(key)
  switch(cmd){
    case 'theme':{
      const mode=document.documentElement.dataset.theme==='dark'?'light':'dark'
      document.documentElement.dataset.theme=mode
      localStorage.setItem('agenda-theme',mode)
      header();break
    }
    case 'profile':
      popupAt(btn,`<div class="who"><strong>${esc(data.nama)}</strong><small>${data.pengguna?'@'+esc(data.pengguna):'Mode demo'}</small></div>`+
        (data.pengguna?button('keluar',icon('log-out')+'Keluar','bad'):button('masuk',icon('log-in')+'Masuk')+button('daftar',icon('user-round-plus')+'Buat akun')))
      break
    case 'masuk':case 'daftar':auth(cmd==='daftar');break
    case 'keluar':
      await api('keluar')
      data=null
      location.hash='beranda'
      await boot()
      auth(false)
      break
    case 'show':{
      const p=btn.previousElementSibling
      p.type=p.type==='text'?'password':'text'
      btn.title=p.type==='text'?'Sembunyikan password':'Tampilkan password'
      btn.setAttribute('aria-label',btn.title)
      btn.innerHTML=icon(p.type==='text'?'eye-off':'eye')
      break
    }
    case 'close':dialog.close();break
    case 'add':editor('jadwal');break
    case 'edit':case 'new':editor(k,id);break
    case 'more':popupAt(btn,button(`edit:${k}:${id}`,icon('pencil',16)+'Edit')+button(`delete:${k}:${id}`,icon('trash2',16)+'Hapus','bad'));break
    case 'delete':{
      const x=data[k].find(r=>r.id===id)
      modal('Hapus '+k+'?',`<p>“${esc(x.judul||x.mk)}” akan dihapus dari agenda. Tindakan ini tidak bisa dibatalkan.</p>
      <form data-route="${k}" data-id="${id}" data-remove="yes">${controls('Hapus','danger')}</form>`)
      break
    }
    case 'day':case 'date':selected=k;month=first(selected);render();break
    case 'month':{
      const d=at(month)
      d.setMonth(d.getMonth()+Number(k))
      if(d.getFullYear()<100||d.getFullYear()>9999)break
      month=selected=iso(d);render();break
    }
    case 'today':selected=today;month=first(today);render();break
    case 'filterday':dayFilter=k;render();break
    case 'filter':filter=k;render();break
  }
}
document.addEventListener('click',e=>{
  const btn=e.target.closest('[data-act]')
  const repeat=btn&&btn===popup.anchor&&!popup.hidden
  popup.hidden=true
  if(working||!btn||repeat)return
  popup.anchor=btn
  action(btn.dataset.act,btn).catch(e=>toast(e.message))
})
document.addEventListener('change',async e=>{
  const check=e.target
  if(!check.dataset.task)return
  if(working){check.checked=!check.checked;return}
  try{
    working=check.disabled=true
    data=await api('tugas/'+check.dataset.task,{selesai:check.checked},'PUT')
    render()
    toast(check.checked?'Tugas selesai!':'Tugas aktif kembali')
  }catch(ex){check.checked=!check.checked;toast(ex.message)}
  finally{working=check.disabled=false}
})
document.addEventListener('input',e=>{
  if(e.target.id==='query'){query=e.target.value;$('#results').innerHTML=taskList()}
})
window.addEventListener('hashchange',()=>{
  popup.hidden=true
  dialog.close()
  selected=today;month=first(selected);dayFilter='semua';filter='aktif';query=''
  render();window.scrollTo(0,0)
})
window.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!popup.hidden){popup.hidden=true;popup.anchor?.focus()}
})
window.addEventListener('resize',()=>popup.hidden=true)
window.addEventListener('scroll',()=>{
  if(!popup.hidden && Math.abs(window.scrollY-popup.scrollOrigin)>6) popup.hidden=true
})
dialog.addEventListener('cancel',e=>{if(working)e.preventDefault()})
document.documentElement.dataset.theme=localStorage.getItem('agenda-theme')||'light'
async function boot(){
  try{data=await api('agenda');render()}
  catch{main.innerHTML='<section class="card"><h2>Agenda belum bisa dimuat.</h2><p>Periksa apakah server berjalan, lalu <a href="/">muat ulang</a>.</p></section>'}
}
setInterval(()=>{
  const now=iso(new Date())
  if(now!==today&&!dialog.open){
    if(selected===today)selected=now
    today=now;month=first(selected);render()
  }
},30000)
boot()
