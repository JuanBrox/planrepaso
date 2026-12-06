import datetime as dt
import uuid
import unicodedata
import streamlit as st

def norm(x):
    return ' '.join(unicodedata.normalize('NFC',str(x)).casefold().split())

def grade(questions, answers):
    return [dict(question=q, correct=a, options=o, answer=x, ok=norm(x)==norm(a)) for (q,a,o),x in zip(questions,answers)]

def review(attempt, only_errors=False):
    if attempt.get('passage'):
        with st.expander('Volver a leer el texto'): st.write(attempt['passage'])
    if not attempt.get('details'):
        st.info('Este intento antiguo solo conserva la puntuación.'); return
    for i,d in enumerate(attempt['details'],1):
        if only_errors and d['ok']: continue
        st.markdown(f"**{i}. {d['question']}**")
        if d.get('options'): st.caption(' · '.join(d['options']))
        if d['ok']: st.success('Tu respuesta: '+str(d['answer']))
        else:
            st.error('Tu respuesta: '+str(d['answer']))
            st.info('Solución: '+str(d['correct']))

def quiz(s,save,topic,passage,questions,key,task='libre',source='Ficha',level='Normal'):
    attempts=s.setdefault('attempts',[])
    retry_key='retry_'+key
    retry=st.session_state.setdefault(retry_key,uuid.uuid4().hex)
    aid=key+'_'+retry
    previous=next((a for a in attempts if a.get('id')==aid),None)
    if previous:
        st.metric('Puntuación',f"{10*previous['score']/previous['total']:.1f}/10")
        st.progress(previous['score']/previous['total'])
        review(previous)
        if st.button('Volver a intentar esta ficha',key='again_'+aid):
            st.session_state[retry_key]=uuid.uuid4().hex; st.rerun()
        return
    with st.form('interactive_'+aid):
        answers=[]
        for i,(q,a,opts) in enumerate(questions):
            st.markdown(f'**{i+1}. {q}**')
            answers.append(st.radio('Elige una respuesta',opts,index=None,key=aid+str(i)) if opts else st.text_input('Tu respuesta',key=aid+str(i)))
        submitted=st.form_submit_button('Corregir y guardar puntuación')
    if submitted:
        if any(x is None or not str(x).strip() for x in answers): st.warning('Contesta todas las preguntas.'); return
        details=grade(questions,answers)
        attempts.append(dict(id=aid,topic=topic,score=sum(d['ok'] for d in details),total=len(details),date=dt.date.today().isoformat(),task=task,source=source,level=level,passage=passage,details=details))
        save(); st.rerun()

def dashboard(s,save):
    st.header('📊 Puntuaciones y repaso')
    all_attempts=[a for a in s.get('attempts',[]) if a.get('total',0)>0]
    if not all_attempts: st.info('Completa una ficha para ver tus resultados.'); return
    topics=['Todos']+sorted({a['topic'] for a in all_attempts})
    topic=st.selectbox('Contenido',topics,key='results_topic')
    attempts=[a for a in all_attempts if topic=='Todos' or a['topic']==topic]
    hits=sum(a['score'] for a in attempts); total=sum(a['total'] for a in attempts)
    a,b,c=st.columns(3); a.metric('Intentos',len(attempts)); b.metric('Nota media ponderada',f'{10*hits/total:.1f}/10'); c.metric('Aciertos',f'{hits}/{total}')
    for t in sorted({a['topic'] for a in attempts}):
        subset=[a for a in attempts if a['topic']==t]; ratio=sum(a['score'] for a in subset)/sum(a['total'] for a in subset)
        st.write(f'{t} · {ratio:.0%}'); st.progress(ratio)
    st.line_chart([10*a['score']/a['total'] for a in attempts],y_label='Nota / 10',x_label='Intento')
    st.dataframe([{'Fecha':a['date'],'Contenido':a['topic'],'Aciertos':f"{a['score']}/{a['total']}",'Nota':round(10*a['score']/a['total'],1)} for a in reversed(attempts)],hide_index=True)
    idx=st.selectbox('Revisar intento',list(range(len(attempts)-1,-1,-1)),format_func=lambda i:f"{i+1} · {attempts[i]['date']} · {attempts[i]['topic']} · {attempts[i]['score']}/{attempts[i]['total']}")
    selected=attempts[idx]; review(selected,st.checkbox('Mostrar solo errores'))
    errors=[(d['question'],d['correct'],d.get('options')) for d in selected.get('details',[]) if not d['ok']]
    if errors:
        st.subheader('🎯 Repasar errores de este intento')
        if selected.get('passage'): st.info(selected['passage'])
        quiz(s,save,selected['topic'],selected.get('passage',''),errors,'review_'+selected['id'],source='Repaso de errores')
