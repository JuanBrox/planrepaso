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

DICTADOS_AMPLIADOS = [
('B y V','Bruno vive cerca del bosque. Su bicicleta es verde. El viernes visitará a su abuela.'),
('B y V','Beatriz bebe agua después de jugar. Vio un barco blanco. Volvió a casa muy contenta.'),
('H','Hugo hizo una hoguera con su padre. Había mucho humo. Hoy han recogido las hojas.'),
('H','La hormiga encontró una hoja. Había hielo en el camino. Su hermana la ayudó.'),
('G y J','Jorge juega con su gato. La jirafa come hojas. Genoveva recoge girasoles.'),
('G y J','El gigante llevaba un jersey rojo. Julia guardó las tijeras. Después dibujó un jardín.'),
('C y Z','Celia compró cerezas. El zorro cruzó el camino. Cinco peces nadaban cerca.'),
('R y RR','El perro corre por la carretera. Rosa recoge rosas. El carro tiene ruedas grandes.'),
('LL y Y','La lluvia cayó sobre la calle. Yolanda llevó una llave. El payaso sonrió.'),
('M antes de P y B','Amparo compró una lámpara. El campo estaba limpio. También llevó un sombrero.'),
('Tildes','El sábado vimos un pájaro. Mi lápiz cayó al suelo. Mamá preparó un bocadillo.'),
('Tildes','El árbol crece junto al río. Nicolás encontró un caracol. Después escuchó música.'),
('Mayúsculas','Carla vive en Puerto de Sagunto. El lunes visitó Valencia. Su amiga Ana fue con ella.'),
('Animales','El conejo blanco salió de su casa. Encontró una zanahoria junto al árbol. Después volvió con sus amigos.'),
('Dinosaurios','Un dinosaurio pequeño caminaba por el valle. Vio un lago brillante. Allí encontró a su familia.'),
('Fantasía','La princesa abrió una puerta secreta. Un unicornio dormía en el jardín. Juntos buscaron una estrella.'),
('Colegio','La profesora escribió tres palabras en la pizarra. Los niños abrieron sus cuadernos. Todos trabajaron con atención.'),
('Naturaleza','El viento movía las ramas. Las nubes cubrieron el cielo. Pronto comenzó a llover.'),
('Invierno','La nieve cubrió las montañas. Los niños hicieron un muñeco. Al volver tomaron chocolate caliente.'),
('Aventura','Lucía encontró un mapa antiguo. Siguió un sendero hasta el río. Allí descubrió una caja de madera.'),
('Preguntas y exclamaciones','¿Dónde está mi mochila? ¡La encontré debajo de la mesa! Ahora puedo ir al colegio.'),
('Repaso general','El miércoles fuimos a la biblioteca. Elegimos un cuento de aventuras. Al llegar a casa, leímos juntos. Fue una tarde estupenda.'),
('Repaso general','Mi abuelo cultiva tomates y zanahorias. Cada mañana riega las plantas. Ayer recogimos una cesta llena. Después preparamos una ensalada.'),
('Repaso general','El pequeño dragón tenía miedo de volar. Sus amigos lo animaron. Poco a poco abrió las alas. ¡Por fin llegó a la montaña!'),
]

def dictation(s,save):
    import streamlit.components.v1 as components
    import json, re, hashlib, unicodedata, difflib, html
    st.header('🎧 Taller de dictados')
    mode=st.radio('Origen del dictado',['Preparados','Escribir texto','Importar archivo'],horizontal=True)
    text=''
    if mode=='Preparados':
        idx=st.selectbox('Elige un dictado',range(len(DICTADOS_AMPLIADOS)),format_func=lambda i:f'{i+1:02d} · {DICTADOS_AMPLIADOS[i][0]}')
        text=DICTADOS_AMPLIADOS[idx][1]
    elif mode=='Escribir texto':
        text=st.text_area('Texto del adulto (ocúltalo antes de empezar)',height=150,key='dict_custom')
    else:
        f=st.file_uploader('Archivo de texto',type=['txt','docx','pdf'],key='dict_upload')
        if f:
            try:
                if f.size>5_000_000: raise ValueError('Máximo 5 MB')
                raw=f.getvalue(); ext=f.name.lower().rsplit('.',1)[-1]
                if ext=='txt':
                    try: text=raw.decode('utf-8-sig')
                    except UnicodeDecodeError: text=raw.decode('cp1252')
                elif ext=='docx':
                    from docx import Document
                    text='\n'.join(p.text for p in Document(io.BytesIO(raw)).paragraphs)
                else:
                    from pypdf import PdfReader
                    text='\n'.join(p.extract_text() or '' for p in PdfReader(io.BytesIO(raw)).pages)
                if not text.strip(): raise ValueError('No se encontró texto. Los PDF escaneados requieren OCR externo.')
                with st.expander('Revisar texto importado (adulto)'): st.text(text)
            except Exception as e: st.error(str(e)); return
    if not text.strip(): st.info('Selecciona o introduce un texto para empezar.'); return
    if len(text)>12000: st.warning('El texto supera 12.000 caracteres. Divídelo en varios dictados.'); return
    if st.button('Preparar / empezar nuevo dictado',key='dict_start'):
        st.session_state.dict_active=text.strip(); st.session_state.dict_run=uuid.uuid4().hex; st.session_state.pop('dict_result',None)
    active=st.session_state.get('dict_active')
    if not active: return
    if active!=text.strip(): st.info('Pulsa Preparar para utilizar el nuevo texto. Mientras tanto se mantiene el dictado anterior.')
    run=st.session_state.dict_run
    phrases=[p.strip() for p in re.split(r'(?<=[.!?…])\s+|\n+',active) if p.strip()]
    st.caption(f'{len(phrases)} frases · Escucha, escribe y corrige al terminar.')
    rate=st.select_slider('Velocidad',[0.55,0.7,0.85,1.0],value=0.7,format_func=lambda v:f'{v:g}×')
    pause=st.slider('Pausa entre frases (segundos)',2,15,5)
    payload=json.dumps(phrases,ensure_ascii=True).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    player='''<style>button{padding:10px;margin:4px;border:0;border-radius:12px;background:#e9def8;color:#35224e;font:15px sans-serif;cursor:pointer}#status{font:15px sans-serif;color:#555}</style>
    <button onclick="play(false)">🔊 Escuchar todo</button><button onclick="one()">▶ Frase actual</button><button onclick="prev()">◀ Anterior</button><button onclick="next()">Siguiente ▶</button><button onclick="stop()">■ Detener</button><p id="status"></p>
    <script>const phrases=PAYLOAD;let i=0,t=null,token=0;const rate=RATE,pause=PAUSE;function status(){document.getElementById('status').textContent='Frase '+(i+1)+' de '+phrases.length}function stop(){token++;clearTimeout(t);speechSynthesis.cancel()}function speak(all,k){if(k!==token)return;status();let u=new SpeechSynthesisUtterance(phrases[i]);u.lang='es-ES';u.rate=rate;let v=speechSynthesis.getVoices().find(v=>v.lang==='es-ES');if(v)u.voice=v;u.onend=()=>{if(all&&k===token&&i<phrases.length-1)t=setTimeout(()=>{i++;speak(true,k)},pause*1000)};u.onerror=()=>{document.getElementById('status').textContent='Audio interrumpido o voz no disponible. Pulsa escuchar de nuevo.'};speechSynthesis.speak(u)}function play(){stop();i=0;speak(true,token)}function one(){stop();speak(false,token)}function prev(){stop();i=Math.max(0,i-1);status();one()}function next(){stop();i=Math.min(phrases.length-1,i+1);status();one()}status();</script>'''
    components.html(player.replace('PAYLOAD',payload).replace('RATE',str(rate)).replace('PAUSE',str(pause)),height=150)
    st.caption('La voz depende del navegador. Frase actual permite repetir tantas veces como quieras.')
    answer=st.text_area('Escribe aquí lo que escuchas',height=220,key='dict_answer_'+run)
    if st.button('Corregir dictado',key='dict_correct'):
        if not answer.strip(): st.warning('Escribe primero el dictado.'); return
        norm=lambda x: ' '.join(unicodedata.normalize('NFC',x).split())
        expected=norm(active).split(); actual=norm(answer).split()
        matcher=difflib.SequenceMatcher(None,expected,actual,autojunk=False)
        hits=sum(b.size for b in matcher.get_matching_blocks()); total=max(len(expected),len(actual),1)
        st.session_state.dict_result=(run,answer,hits,total)
        s['attempts'].append(dict(id=uuid.uuid4().hex,topic='Dictado',score=hits,total=total,date=dt.date.today().isoformat(),task='libre')); save()
    result=st.session_state.get('dict_result')
    if result and result[0]==run:
        _,submitted,hits,total=result
        st.metric('Palabras coincidentes',f'{hits}/{total}')
        st.success('¡Perfecto!') if hits==total else st.info('Revisa las palabras, mayúsculas, tildes y signos de puntuación.')
        st.write('Texto correcto:'); st.text(active)
        st.write('Comparación (− tu texto / + texto correcto):')
        st.code('\n'.join(x for x in difflib.ndiff(submitted.split(),active.split()) if not x.startswith('? ')),language=None)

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
            story.extend([p('Nombre: __________________________    Fecha: ______________',11),Spacer(1,8),p('Lee cada enunciado y responde según las instrucciones.' if language else 'Resuelve las operaciones. Puedes usar el espacio para calcular.',11),Spacer(1,8)])
            if passage:
                story.extend([card([p('Lee con atención',12,True,accent),Spacer(1,4),p(passage,12)],pale),PageBreak(),p('Ahora responde a las preguntas',18,True,accent),Spacer(1,12)])
        for i,(q,a,opts) in enumerate(qs):
            content=[p(f'{i+1}.  {q}',13,True)]
            if solutions: content.extend([Spacer(1,5),p('Respuesta: '+a,12,True,accent)])
            elif opts: content.extend([Spacer(1,6),p('     '.join('□ '+o for o in opts).replace('□','[ ]'),11)])
            else: content.extend([Spacer(1,18),p('Respuesta: ______________________________' if language else 'Resultado: ____________________',12)])
            story.extend([KeepTogether([card(content,HexColor(colors[i%5])),Spacer(1,8)])])
        if not solutions: story.extend([Spacer(1,4),p('Mi esfuerzo de hoy:   [ ] Bien    [ ] Muy bien    [ ] ¡Lo he intentado!',11,True,accent)])
    def footer(c,doc):
        c.setFillColor(accent);c.setFont('Helvetica',9);c.drawString(42,22,'Misión Súper Repaso  |  Aprende a tu ritmo');c.drawRightString(553,22,str(doc.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer);return out.getvalue()

def worksheet_questions(topic, seed, level):
    passage, qs = generate(topic, seed, level)
    if topic == 'Sustantivos':
        r = random.Random(seed)
        examples = [
            ('Rodea el sustantivo.', 'conejo', ['bonito','conejo','correr']),
            ('Subraya los sustantivos: La princesa juega con su perro en el jardín.', 'princesa, perro, jardín', None),
            ('Escribe tres nombres de animales.', 'Respuesta libre: gato, perro, caballo.', None),
            ('Identifica el sustantivo propio.', 'Valencia', ['Valencia','ciudad','playa']),
            ('Completa con un sustantivo: El ___ duerme en el sofá.', 'Respuesta libre: gato.', None),
            ('Subraya los sustantivos: La niña lleva una mochila al colegio.', 'niña, mochila, colegio', None),
            ('Rodea el sustantivo que nombra un lugar.', 'biblioteca', ['biblioteca','alegre','saltar']),
            ('Escribe dos nombres de objetos de clase.', 'Respuesta libre: lápiz, cuaderno.', None),
        ]
        qs = r.sample(examples, 5)
        qs = [(q,a,r.sample(o,len(o)) if o else None) for q,a,o in qs]
    return passage, qs

def printable(s,save):
    st.header('🖨️ Fichas imprimibles'); topic=st.selectbox('Contenido',list(LESSONS),key='print_topic'); seed=st.session_state.setdefault('pdfseed_'+topic,uuid.uuid4().hex)
    level=st.selectbox('Dificultad',['Inicial','Normal','Avanzada'],index=1,key='pdf_level') if topic in list(LESSONS)[4:] else 'Normal'
    if st.button('Otra ficha'): st.session_state['pdfseed_'+topic]=uuid.uuid4().hex;st.rerun()
    passage,qs=worksheet_questions(topic,seed,level); pdf=worksheet_pdf(topic,passage,qs)
    import unicodedata
    slug=unicodedata.normalize('NFKD',topic).encode('ascii','ignore').decode().lower().replace(' ','-')
    st.caption('Ficha preparada: '+topic)
    if passage:
        st.caption(f'{len(passage.split())} palabras · Tiempo orientativo: 3–5 minutos')
        st.info(passage)
    import resultados
    # Las preguntas abiertas de la ficha impresa requieren valoración humana.
    # En modo interactivo se usan preguntas con una solución inequívoca.
    mode=st.radio('Modo',['Responder en pantalla','Vista para imprimir'],horizontal=True,key='worksheet_mode')
    if mode=='Responder en pantalla':
        if any(not opts and not a.isdigit() for q,a,opts in qs):
            passage,qs=generate(topic,seed,level)
            pdf=worksheet_pdf(topic,passage,qs)
            st.caption('Versión interactiva con respuestas objetivas; el PDF descargado corresponde a esta versión.')
        resultados.quiz(s,save,topic,passage,qs,'sheet_'+slug+'_'+seed+'_'+level,level=level)
    else:
        for i,(q,_,opts) in enumerate(qs,1):
            st.markdown(f'**{i}. {q}**')
            if opts: st.write(' · '.join(opts))
            else: st.caption('________________________________')
    st.download_button('Descargar ficha de '+topic,pdf,f'ficha-{slug}.pdf','application/pdf',key='pdf_download_'+slug+'_'+seed+'_'+level+'_'+mode,on_click='ignore')
