import streamlit as st
import datetime as dt
import json
import calendar
import urllib.request
import urllib.parse
from practice import LESSONS, generate, suggested
import uuid
import extras

st.set_page_config(page_title='Misión Súper Repaso',page_icon='🦄',layout='wide')
TOPICS=['Sustantivos','Adjetivos','Sílaba tónica','Comprensión lectora','Sumas','Restas','Tablas de multiplicar','Multiplicaciones','Divisiones']
PLAN={6:('Lengua','Identificar sustantivos y adjetivos'),7:('Lengua','Practicar sílaba tónica y comprensión'),8:('Matemáticas','Practicar sumas, restas y tablas'),9:('Matemáticas','Revisar y realizar las tareas que envíe Gema'),10:('Lengua','Revisar y realizar las tareas que envíe Gema'),11:('Matemáticas','Revisar y realizar las tareas que envíe Gema'),13:('Lengua','Repasar sustantivos y adjetivos'),14:('Matemáticas','Practicar tablas y multiplicaciones'),15:('Lengua','Clasificar palabras y separar sílabas'),16:('Matemáticas','Practicar divisiones'),17:('Lengua','Practicar comprensión lectora'),18:('Matemáticas','Repaso general')}
def initial():
    tasks=[]
    for d in range(6,19):
        date=f'2026-12-{d:02}'
        if d in PLAN:
            subject,title=PLAN[d];tasks.append(dict(id=f'{d}-a',date=date,subject=subject,title=title,minutes=15,done=False,source='Plan propuesto',notes=''))
        tasks.append(dict(id=f'{d}-b',date=date,subject='Lectura',title='Leer un cuento o libro',minutes=15,done=False,source='Recomendación de Gema',notes=''))
    return dict(tasks=tasks,levels={},stars=[],notes={})

def remote(method='GET',data=None):
    cfg=st.secrets['storage']; url=cfg['url'].rstrip('/')+'/rest/v1/repaso?id=eq.carla'; key=cfg['key']
    headers={'apikey':key,'Authorization':'Bearer '+key,'Content-Type':'application/json','Prefer':'return=representation'}
    req=urllib.request.Request(url,headers=headers,method=method,data=json.dumps(data).encode() if data is not None else None)
    with urllib.request.urlopen(req,timeout=10) as r: return json.loads(r.read() or b'[]')

if 'auth' in st.secrets:
    import hmac
    if not st.session_state.get('authenticated'):
        password=st.text_input('Contraseña familiar',type='password')
        if st.button('Entrar'):
            if hmac.compare_digest(password,str(st.secrets['auth']['password'])): st.session_state.authenticated=True;st.rerun()
            else: st.error('Contraseña incorrecta')
        st.stop()
if 'state' not in st.session_state:
    st.session_state.state=initial()
    if 'storage' in st.secrets:
        try:
            rows=remote()
            if rows: st.session_state.state=rows[0]['data'] or initial()
            else: st.warning('No existe la fila carla en Supabase. Configúrala antes de guardar.')
        except Exception as e: st.warning('No se pudo cargar el almacenamiento. No se guardarán cambios hasta recargar correctamente.');st.session_state.storage_failed=True
s=st.session_state.state
s.setdefault('attempts',[])
s.setdefault('sheets',[])

def save():
    if 'storage' in st.secrets and not st.session_state.get('storage_failed'):
        try:
            if not remote('PATCH',{'data':s}): st.error('No se encontró la fila de almacenamiento.')
        except Exception: st.error('No se pudo guardar en la nube. Descarga una copia JSON.')

st.title('🦄 Misión Súper Repaso')
st.caption('Carla · 3.º de Primaria · Diciembre 2026')
if 'storage' not in st.secrets: st.info('Modo sesión: descarga una copia JSON antes de cerrar. Puedes activar guardado permanente con Supabase.')
completed=sum(t['done'] for t in s['tasks']); a,b,c=st.columns(3);a.metric('Tareas realizadas',f'{completed}/{len(s["tasks"])}');b.metric('Estrellas',len(s['stars']));c.metric('Contenidos dominados',sum(v=='Dominado' for v in s['levels'].values()))
st.progress(completed/max(1,len(s['tasks'])))
page=st.sidebar.radio('Menú',['📅 Calendario','🎮 Practicar','📝 Tareas','📚 Seguimiento','⭐ Recompensas','📷 Fichas','⏳ Concentración','🎧 Dictados','🧠 Memoria','🖨️ Imprimir','💾 Copias'])
if page=='📅 Calendario':
    month=st.date_input('Mes del calendario',dt.date(2026,12,1),key='month');st.subheader(month.strftime('%m / %Y'))
    cols=st.columns(7)
    for col,name in zip(cols,['L','M','X','J','V','S','D']): col.markdown('**'+name+'**')
    for week in calendar.Calendar().monthdayscalendar(month.year,month.month):
        cols=st.columns(7)
        for col,d in zip(cols,week):
            if not d: continue
            date=dt.date(month.year,month.month,d).isoformat(); tasks=[t for t in s['tasks'] if t['date']==date]; done=sum(t['done'] for t in tasks)
            if col.button(f'{d}'+(' ✅' if tasks and done==len(tasks) else ' 📝' if tasks else ''),key='cal'+date,use_container_width=True): st.session_state.selected=date
    selected=st.date_input('Día seleccionado',dt.date.fromisoformat(st.session_state.get('selected','2026-12-06')),key='selected_'+st.session_state.get('selected','2026-12-06'))
    st.subheader(selected.strftime('%d/%m/%Y'))
    for t in [t for t in s['tasks'] if t['date']==selected.isoformat()]:
        val=st.checkbox(f"{t['subject']} · {t['title']} ({t['minutes']} min)",value=t['done'],key='day'+t['id'])
        if val!=t['done']: t['done']=val;save();st.rerun()
    note=st.text_area('Observaciones del día',s['notes'].get(selected.isoformat(),''),key='note'+selected.isoformat())
    if st.button('Guardar observaciones'): s['notes'][selected.isoformat()]=note;save()
    st.caption('Repaso escolar confirmado: 3 y 10 Lengua; 9 y 11 Matemáticas. El resto es una propuesta flexible.')
elif page=='🎮 Practicar':
    st.header('🎮 Entrena tus superpoderes')
    tasks=sorted(s['tasks'],key=lambda t:t['date'])
    options=['libre']+[t['id'] for t in tasks]
    lookup={t['id']:t for t in tasks}
    chosen=st.selectbox('Elige una tarea',options,format_func=lambda x:'Práctica libre' if x=='libre' else lookup[x]['date']+' · '+lookup[x]['title'])
    task=lookup.get(chosen)
    if task:
        st.info(task['notes'] or task['title'])
        st.caption('Ejercicios de refuerzo; no sustituyen las fichas de la profesora.')
        extras.show_sheets(s,chosen)
    topic=st.selectbox('Contenido',suggested(task) if task else list(LESSONS),key='topic'+chosen)
    st.subheader(topic)
    st.write(LESSONS[topic][0]);st.success('Ejemplo: '+LESSONS[topic][1])
    level=st.selectbox("Dificultad",["Inicial","Normal","Avanzada"],index=1)
    context=chosen+topic+level
    if st.session_state.get('quiz_context')!=context or st.button('🔄 Nueva ronda'):
        st.session_state.quiz_context=context;st.session_state.quiz_seed=uuid.uuid4().hex;st.session_state.quiz_result=None
    seed=st.session_state.quiz_seed
    passage,questions=generate(topic,seed,level)
    if passage: st.info(passage)
    with st.form('quiz'+seed):
        answers=[]
        for i,(q,a,opts) in enumerate(questions):
            st.markdown(f'**{i+1}. {q}**')
            answers.append(st.radio('Respuesta',opts,index=None,key=seed+str(i),label_visibility='collapsed') if opts else st.text_input('Respuesta',key=seed+str(i)))
        submitted=st.form_submit_button('Comprobar respuestas')
    if submitted:
        if any(x is None or not str(x).strip() for x in answers): st.warning('Completa todas las respuestas.')
        else:
            score=sum(str(x).strip().casefold()==a.casefold() for x,(_,a,_) in zip(answers,questions))
            st.session_state.quiz_result=(score,answers)
            if not any(a.get('id')==seed for a in s['attempts']):
                s['attempts'].append(dict(id=seed,topic=topic,score=score,total=len(questions),date=dt.date.today().isoformat(),task=chosen));save()
    result=st.session_state.get('quiz_result')
    if result:
        score,answers=result
        st.metric('Aciertos',f'{score}/{len(questions)}');st.progress(score/len(questions))
        if score==len(questions): st.success('¡Misión conseguida!');st.balloons()
        else: st.info('¡Buen esfuerzo! Revisa las respuestas y vuelve a intentarlo.')
        for i,(q,a,_) in enumerate(questions):
            if str(answers[i]).strip().casefold()==a.casefold(): st.write(f'✅ {q}: {a}')
            else: st.write(f'💡 {q} — respuesta correcta: {a}')
    if task and st.button('Marcar tarea como realizada (incluidas las fichas del colegio)'):
        task['done']=True;save();st.success('Tarea completada')
    if s['attempts']:
        st.subheader('Últimas prácticas');st.dataframe([{k:a[k] for k in ('date','topic','score','total')} for a in s['attempts'][-15:][::-1]],hide_index=True)
elif page=='📝 Tareas':
    import uuid
    st.subheader('Añadir tareas de Gema')
    with st.form('add'):
        date=st.date_input('Fecha',dt.date(2026,12,9));subject=st.selectbox('Asignatura',['Lengua','Matemáticas','Lectura','Otra']);title=st.text_input('Tarea o ficha');notes=st.text_area('Instrucciones / páginas');minutes=st.number_input('Minutos',5,120,15);source=st.selectbox('Origen',['Profesora','Refuerzo en casa'])
        if st.form_submit_button('Añadir tarea'):
            if title.strip(): s['tasks'].append(dict(id=uuid.uuid4().hex,date=date.isoformat(),subject=subject,title=title,minutes=minutes,done=False,source=source,notes=notes));save();st.rerun()
            else: st.warning('Escribe una tarea.')
    filt=st.selectbox('Mostrar',['Todas','Pendientes','Completadas'])
    for t in sorted(s['tasks'],key=lambda t:t['date']):
        if filt=='Pendientes' and t['done'] or filt=='Completadas' and not t['done']: continue
        with st.expander(f"{'✅' if t['done'] else '⬜'} {t['date']} · {t['title']}"):
            with st.form('edit'+t['id']):
                title=st.text_input('Tarea',t['title']);date=st.date_input('Fecha',dt.date.fromisoformat(t['date']));subject=st.selectbox('Asignatura',['Lengua','Matemáticas','Lectura','Otra'],index=['Lengua','Matemáticas','Lectura','Otra'].index(t['subject']));minutes=st.number_input('Minutos',5,120,int(t['minutes']));notes=st.text_area('Instrucciones',t['notes']);done=st.checkbox('Completada',t['done']);st.caption(t['source'])
                if st.form_submit_button('Guardar cambios'):
                    if title.strip(): t.update(title=title,date=date.isoformat(),subject=subject,minutes=minutes,notes=notes,done=done);save();st.rerun()
            if st.button('Eliminar tarea',key='del'+t['id']): s['tasks'].remove(t);save();st.rerun()
elif page=='📚 Seguimiento':
    st.subheader('Semáforo de aprendizaje')
    with st.form('levels'):
        values={}
        for topic in TOPICS:
            opts=['Sin evaluar','Necesita ayuda','En proceso','Dominado'];values[topic]=st.selectbox(topic,opts,index=opts.index(s['levels'].get(topic,'Sin evaluar')))
        if st.form_submit_button('Guardar evaluación'): s['levels']=values;save();st.rerun()
elif page=='⭐ Recompensas':
    st.subheader('Una estrella por el esfuerzo diario')
    for d in range(6,19):
        date=f'2026-12-{d:02}';val=st.checkbox(f'⭐ {d} de diciembre',date in s['stars'],key='star'+date)
        if val!=(date in s['stars']):
            if val:s['stars'].append(date)
            else:s['stars'].remove(date)
            save();st.rerun()
    for n,label in [(3,'Elegir una película'),(6,'Preparar un postre'),(10,'Elegir un plan familiar'),(13,'Diploma de Súper Estudiante')]: st.write(('🏆' if len(s['stars'])>=n else '🔒')+f' {n} estrellas: {label}')
elif page=='📷 Fichas': extras.sheets(s,save)
elif page=='⏳ Concentración': extras.timer()
elif page=='🎧 Dictados': extras.dictation(s,save)
elif page=='🧠 Memoria': extras.memory(s,save)
elif page=='🖨️ Imprimir': extras.printable()
else:
    st.download_button('Descargar copia JSON',json.dumps(s,ensure_ascii=False,indent=2),'repaso.json','application/json')
    file=st.file_uploader('Restaurar copia',type='json')
    if file and st.button('Restaurar (reemplaza datos actuales)'):
        try:
            data=json.load(file);assert isinstance(data,dict) and all(k in data for k in ['tasks','levels','stars','notes']);assert isinstance(data['tasks'],list) and isinstance(data['levels'],dict) and isinstance(data['stars'],list) and isinstance(data['notes'],dict)
            for t in data['tasks']:
                assert all(k in t for k in ['id','date','subject','title','minutes','done','source','notes']);dt.date.fromisoformat(t['date']);assert t['subject'] in ['Lengua','Matemáticas','Lectura','Otra'] and 5<=t['minutes']<=120
            st.session_state.state=data;s=data;save();st.rerun()
        except Exception: st.error('Copia no válida.')
