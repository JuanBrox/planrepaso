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

def worksheet_pdf(topic, passage, qs):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.colors import HexColor, white
    from reportlab.graphics.shapes import Drawing, Circle, Ellipse, Polygon, Rect, Line
    from xml.sax.saxutils import escape
    import math
    language = topic in list(LESSONS)[:4]
    accent = HexColor('#7955A6' if language else '#247D70')
    pale = HexColor('#F3EAFB' if language else '#E4F5EF')
    ink = HexColor('#27354A')
    colors = ['#F3EAFB','#E5F3FC','#FFF0D9','#E4F5EF','#FCE7EC']
    def star(x,y,r):
        pts=[]
        for i in range(10):
            a=math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*.43; pts.extend([x+rr*math.cos(a),y+rr*math.sin(a)])
        return Polygon(pts,fillColor=HexColor('#F4BD49'),strokeColor=None)
    def mascot():
        d=Drawing(86,68)
        if language:
            for x in [32,48]:
                d.add(Ellipse(x,49,7,17,fillColor=white,strokeColor=accent));d.add(Ellipse(x,51,3,11,fillColor=HexColor('#F5B9D2'),strokeColor=None))
            d.add(Ellipse(40,25,25,20,fillColor=white,strokeColor=accent))
            for x in [31,49]: d.add(Circle(x,28,2.5,fillColor=ink,strokeColor=None));d.add(Circle(x,19,4,fillColor=HexColor('#F5B9D2'),strokeColor=None))
            d.add(Circle(40,22,3,fillColor=accent,strokeColor=None))
        else:
            green=HexColor('#79C6A0')
            d.add(Polygon([9,17,29,30,39,12],fillColor=green,strokeColor=None));d.add(Ellipse(42,22,23,15,fillColor=green,strokeColor=None));d.add(Rect(49,20,13,28,fillColor=green,strokeColor=None));d.add(Ellipse(61,47,19,13,fillColor=green,strokeColor=None));d.add(Circle(67,50,3,fillColor=ink,strokeColor=None));d.add(Line(65,42,76,42,strokeColor=ink));
            for x in [33,52]: d.add(Rect(x,4,9,15,rx=3,ry=3,fillColor=green,strokeColor=None))
            for x in [29,39,49]: d.add(Circle(x,27,3,fillColor=accent,strokeColor=None))
        d.add(star(10,55,7));return d
    def p(t,size=12,bold=False,color=ink):
        return Paragraph(escape(str(t)).replace('\n','<br/>'),ParagraphStyle('x',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=size*1.3,textColor=color))
    def card(content,bg):
        t=Table([[content]],colWidths=[511]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),bg),('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]));return t
    out=io.BytesIO(); doc=SimpleDocTemplate(out,pagesize=A4,leftMargin=42,rightMargin=42,topMargin=32,bottomMargin=40)
    story=[]
    for solutions in [False,True]:
        if solutions: story.append(PageBreak())
        header=Table([[[p('MISIÓN SÚPER REPASO  •  3.º PRIMARIA',10,True,accent),Spacer(1,5),p(('Soluciones: ' if solutions else '')+topic,23,True),p('Guía de corrección' if solutions else '¡Cada pequeño paso cuenta!',11)],mascot()]],colWidths=[410,101]);header.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),pale),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),12)]));story.extend([header,Spacer(1,12)])
        if not solutions:
            story.extend([p('Nombre: __________________________    Fecha: ______________',11),Spacer(1,8),p('Lee y marca la respuesta correcta.' if language else 'Resuelve las operaciones. Puedes usar el espacio para calcular.',11),Spacer(1,8)])
            if passage: story.extend([card([p('Lee con atención',12,True,accent),Spacer(1,4),p(passage,11)],pale),Spacer(1,8)])
        for i,(q,a,opts) in enumerate(qs):
            content=[p(f'{i+1}.  {q}',13,True)]
            if solutions: content.extend([Spacer(1,5),p('Respuesta: '+a,12,True,accent)])
            elif opts: content.extend([Spacer(1,6),p('     '.join('□ '+o for o in opts).replace('□','[ ]'),11)])
            else: content.extend([Spacer(1,18),p('Resultado: ____________________',12)])
            story.extend([KeepTogether([card(content,HexColor(colors[i%5])),Spacer(1,8)])])
        if not solutions: story.extend([Spacer(1,4),p('Mi esfuerzo de hoy:   [ ] Bien    [ ] Muy bien    [ ] ¡Lo he intentado!',11,True,accent)])
    def footer(c,doc):
        c.setFillColor(accent);c.setFont('Helvetica',9);c.drawString(42,22,'Misión Súper Repaso  |  Aprende a tu ritmo');c.drawRightString(553,22,str(doc.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer);return out.getvalue()

def printable():
    st.header('🖨️ Fichas imprimibles'); topic=st.selectbox('Contenido',list(LESSONS),key='print_topic'); seed=st.session_state.setdefault('pdfseed_'+topic,uuid.uuid4().hex)
    level=st.selectbox('Dificultad',['Inicial','Normal','Avanzada'],index=1,key='pdf_level') if topic in list(LESSONS)[4:] else 'Normal'
    if st.button('Otra ficha'): st.session_state['pdfseed_'+topic]=uuid.uuid4().hex;st.rerun()
    passage,qs=generate(topic,seed,level); pdf=worksheet_pdf(topic,passage,qs)
    import unicodedata
    slug=unicodedata.normalize('NFKD',topic).encode('ascii','ignore').decode().lower().replace(' ','-')
    st.caption('Ficha preparada: '+topic)
    if passage: st.info(passage)
    for q,_,_ in qs: st.write(q)
    st.download_button('Descargar ficha de '+topic,pdf,f'ficha-{slug}.pdf','application/pdf',key='pdf_download_'+slug+'_'+seed+'_'+level,on_click='ignore')
