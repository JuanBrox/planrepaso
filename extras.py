import streamlit as st
import datetime as dt
import base64, io, time, random, uuid
from PIL import Image, ImageOps
from practice import generate, LESSONS
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

DICTADOS=['El conejo blanco corre por el jardín.','La princesa encontró una pequeña mariposa.','Mi abuelo prepara una tortilla de patatas.','Los dinosaurios vivían hace muchos años.','Carla guarda los libros en su mochila azul.','El sábado iremos a la biblioteca.']

def image_bytes(file):
    if file.size>10_000_000: raise ValueError('Máximo 10 MB por imagen')
    with Image.open(file) as im:
        im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((1800,1800)); out=io.BytesIO(); im.save(out,'JPEG',quality=82); return base64.b64encode(out.getvalue()).decode()

def show_sheets(s,task=None):
    for f in s.get('sheets',[]):
        if task is not None and f['task']!=task: continue
        st.markdown('**'+f['title']+'**'); raw=base64.b64decode(f['image']); st.image(raw); st.download_button('Descargar imagen',raw,f['id']+'.jpg','image/jpeg',key='download'+f['id'])

def sheets(s,save):
    st.header('📷 Fichas de la profesora')
    tasks={t['id']:t for t in s['tasks']}
    with st.form('upload_sheet'):
        title=st.text_input('Título de la ficha'); date=st.date_input('Fecha de trabajo'); subject=st.selectbox('Asignatura',['Lengua','Matemáticas','Lectura','Otra']); task=st.selectbox('Vincular a tarea',['nueva']+list(tasks),format_func=lambda x:'Crear nueva tarea' if x=='nueva' else tasks[x]['date']+' · '+tasks[x]['title']); files=st.file_uploader('Fotografías (JPG, PNG, WEBP)',type=['jpg','jpeg','png','webp'],accept_multiple_files=True)
        if st.form_submit_button('Guardar fichas'):
            try:
                if not title.strip() or not files: raise ValueError('Añade título e imágenes')
                images=[image_bytes(f) for f in files]
                if sum(len(f['image']) for f in s['sheets'])+sum(map(len,images))>8_000_000: raise ValueError('Límite total de imágenes alcanzado. Descarga y elimina fichas antiguas.')
                if task=='nueva':
                    task=uuid.uuid4().hex; s['tasks'].append(dict(id=task,date=date.isoformat(),subject=subject,title=title,minutes=15,done=False,source='Profesora',notes='Realizar la ficha adjunta'))
                for i,img in enumerate(images): s['sheets'].append(dict(id=uuid.uuid4().hex,task=task,title=f'{title} ({i+1})',image=img))
                save(); st.rerun()
            except Exception as e: st.error(str(e))
    st.caption('Las imágenes se guardan comprimidas en la misma copia JSON y en Supabase si está configurado. No se interpretan ni corrigen automáticamente.')
    for f in list(s['sheets']):
        with st.expander(f['title']):
            raw=base64.b64decode(f['image']); st.image(raw); st.download_button('Descargar',raw,f['id']+'.jpg','image/jpeg',key='file'+f['id'])
            if st.checkbox('Confirmar eliminación',key='confirm'+f['id']) and st.button('Eliminar ficha',key='remove'+f['id']): s['sheets'].remove(f); save(); st.rerun()

def timer():
    st.header('⏳ Concentración'); mins=st.selectbox('Duración en minutos',[5,10,15,20],index=2)
    if st.button('Empezar / reiniciar'): st.session_state.deadline=time.time()+mins*60; st.session_state.timer_total=mins*60
    if st.button('Detener'): st.session_state.pop('deadline',None)
    @st.fragment(run_every=1)
    def clock():
        end=st.session_state.get('deadline'); left=max(0,int(end-time.time()+0.99)) if end else mins*60
        st.title(f'{left//60:02}:{left%60:02}'); st.progress(left/(st.session_state.get('timer_total',mins*60)) if end else 1.)
        if end and not left: st.success('¡Tiempo cumplido! Descansa y muévete un poco.')
    clock()

def dictation(s,save):
    import streamlit.components.v1 as components
    st.header('🎧 Dictados'); idx=st.selectbox('Dictado',range(len(DICTADOS)),format_func=lambda i:f'Dictado {i+1}'); phrase=DICTADOS[idx]
    import json
    components.html('<button onclick="speak()">🔊 Escuchar dictado</button><script>function speak(){speechSynthesis.cancel();let u=new SpeechSynthesisUtterance('+json.dumps(phrase,ensure_ascii=True)+');u.lang="es-ES";u.rate=0.75;speechSynthesis.speak(u)}</script>',height=55)
    st.caption('Audio mediante la voz del navegador; depende del dispositivo.')
    answer=st.text_area('Escribe lo que escuchas',key='dict'+str(idx))
    if st.button('Corregir dictado'):
        if not answer.strip(): st.warning('Escribe primero el dictado.'); return
        ok=answer.strip()==phrase; st.write('✅ ¡Perfecto!' if ok else 'Revisa mayúsculas, tildes y puntuación.'); st.info(phrase); s['attempts'].append(dict(id=uuid.uuid4().hex,topic='Dictado',score=int(ok),total=1,date=dt.date.today().isoformat(),task='libre')); save()

def memory(s,save):
    st.header('🧠 Memoria de parejas'); pairs=['2 × 3','6','4 × 3','12','5 × 4','20','7 × 3','21','8 × 4','32','9 × 5','45']
    if 'deck' not in st.session_state or st.button('Nueva partida'):
        deck=list(range(12));random.shuffle(deck);st.session_state.deck=deck;st.session_state.open_cards=[];st.session_state.matched=[];st.session_state.moves=0
    ss=st.session_state
    if len(ss.open_cards)==2:
        if st.button('Continuar'):
            a,b=ss.open_cards
            if ss.deck[a]//2==ss.deck[b]//2: ss.matched.extend([a,b])
            ss.open_cards=[];st.rerun()
    for start in range(0,12,4):
        for i,col in zip(range(start,start+4),st.columns(4)):
            visible=i in ss.open_cards or i in ss.matched
            if col.button(pairs[ss.deck[i]] if visible else '❓',key='mem'+str(i),disabled=visible or len(ss.open_cards)==2,use_container_width=True): ss.open_cards.append(i);ss.moves+=int(len(ss.open_cards)==2);st.rerun()
    st.write(f'Parejas: {len(ss.matched)//2}/6 · Intentos: {ss.moves}')
    if len(ss.matched)==12: st.success('¡Todas las parejas encontradas!')

def printable():
    st.header('🖨️ Fichas imprimibles'); topic=st.selectbox('Contenido',list(LESSONS)); seed=st.session_state.setdefault('pdfseed',uuid.uuid4().hex)
    if st.button('Otra ficha'): st.session_state.pdfseed=uuid.uuid4().hex;st.rerun()
    passage,qs=generate(topic,seed); out=io.BytesIO(); c=canvas.Canvas(out,pagesize=A4)
    import textwrap
    for solutions in [False,True]:
        y=790;c.setFont('Helvetica-Bold',18);c.drawString(40,y,('Soluciones: ' if solutions else 'Misión Súper Repaso: ')+topic);y-=35;c.setFont('Helvetica',12)
        if not solutions: c.drawString(40,y,'Nombre: _____________________  Fecha: __________');y-=30
        if passage and not solutions:
            for line in textwrap.wrap(passage,85): c.drawString(40,y,line);y-=16
            y-=15
        for i,(q,a,opts) in enumerate(qs):
            for line in textwrap.wrap(f'{i+1}. {q}',85): c.drawString(40,y,line);y-=17
            if solutions: c.drawString(55,y,a)
            elif opts: c.drawString(55,y,' / '.join(opts))
            else: c.drawString(55,y,'___________________')
            y-=48
        c.showPage()
    c.save();st.download_button('Descargar ficha PDF con soluciones',out.getvalue(),'ficha.pdf','application/pdf')
