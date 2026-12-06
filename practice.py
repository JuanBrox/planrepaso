import random

LESSONS={
'Sustantivos':('Nombran personas, animales, lugares o cosas.','La niña juega con el perro. Niña y perro son sustantivos.'),
'Adjetivos':('Explican cómo es un sustantivo.','El conejo blanco: blanco es un adjetivo.'),
'Sílaba tónica':('Es la sílaba que pronunciamos con más fuerza.','ca-MI-no: la sílaba tónica es mi.'),
'Comprensión lectora':('Lee despacio y busca las pistas en el texto.','Si Ana lleva un paraguas porque llueve, sabemos por qué lo lleva.'),
'Sumas':('Coloca unidades debajo de unidades y decenas debajo de decenas. Si llegas a diez, lleva una decena.','28 + 15 = 43'),
'Restas':('Resta por columnas desde las unidades. Si no tienes suficientes unidades, cambia una decena por diez unidades.','42 − 17 = 25'),
'Tablas de multiplicar':('Multiplicar es sumar varias veces la misma cantidad.','4 × 3 = 4 + 4 + 4 = 12'),
'Multiplicaciones':('Multiplica primero las unidades y luego las decenas, llevando cuando haga falta.','23 × 3 = 69'),
'Divisiones':('Dividir es repartir en partes iguales.','20 ÷ 4 = 5, porque 5 × 4 = 20.')}
WORDS={'Sustantivos':[('¿Cuál es un sustantivo?',a,[a,b,c]) for a,b,c in [('castillo','bonito','correr'),('conejo','rápido','saltar'),('Carla','verde','leer'),('playa','grande','nadar'),('mesa','alta','comer'),('Valencia','alegre','viajar')]],'Adjetivos':[('¿Cuál es el adjetivo de «'+s+'»?',a,[a,b,c]) for s,a,b,c in [('La gata blanca duerme','blanca','gata','duerme'),('El árbol alto crece','alto','árbol','crece'),('La niña alegre canta','alegre','niña','canta'),('El coche rojo corre','rojo','coche','corre'),('La mochila pesada cae','pesada','mochila','cae'),('El perro pequeño ladra','pequeño','perro','ladra')]],'Sílaba tónica':[('¿Cuál es la sílaba tónica de '+w+'?',a,o) for w,a,o in [('camino','mi',['ca','mi','no']),('pelota','lo',['pe','lo','ta']),('árbol','ár',['ár','bol']),('ratón','tón',['ra','tón']),('música','mú',['mú','si','ca']),('mariposa','po',['ma','ri','po','sa'])]]}
READINGS=[('El sábado, Luna encontró un conejo junto al huerto. Le puso agua y avisó a su abuelo. Juntos buscaron a su dueño y lo encontraron en la casa vecina.', [('¿Cuándo encontró el conejo?','El sábado',['El lunes','El sábado','El jueves']),('¿Dónde estaba?','Junto al huerto',['En el colegio','Junto al huerto','En la playa']),('¿A quién avisó?','A su abuelo',['A su amiga','A su abuelo','A su profesora']),('¿Qué le puso?','Agua',['Leche','Agua','Pan']),('¿Dónde estaba el dueño?','En la casa vecina',['En la casa vecina','En el parque','En el mercado'])]),('Mario llevó tres libros a la biblioteca. Eligió un cuento de dinosaurios para leer en casa. Antes de salir, ayudó a una niña a encontrar su mochila azul.', [('¿Dónde fue Mario?','A la biblioteca',['Al cine','A la biblioteca','Al zoo']),('¿Cuántos libros llevó?','Tres',['Dos','Tres','Cinco']),('¿De qué era el cuento?','Dinosaurios',['Piratas','Dinosaurios','Cocina']),('¿A quién ayudó?','A una niña',['A un perro','A una niña','A su abuelo']),('¿De qué color era la mochila?','Azul',['Roja','Azul','Verde'])])]
def generate(topic,seed,level="Normal"):
 r=random.Random(seed); passage=''; qs=[]
 if topic in WORDS: qs=r.sample(WORDS[topic],5)
 elif topic=='Comprensión lectora': passage,qs=r.choice(READINGS)
 else:
  for _ in range(5):
   if topic=='Sumas': a,b=r.randint(15,499),r.randint(15,499); op='+'; ans=a+b
   elif topic=='Restas': a=r.randint(50,999);b=r.randint(10,a);op='−';ans=a-b
   elif topic=='Divisiones': b=r.randint(2,9);ans=r.randint(2,10);a=b*ans;op='÷'
   else: a=r.randint(2,10) if topic=='Tablas de multiplicar' else r.randint(11,99);b=r.randint(2,9);op='×';ans=a*b
   if level=='Inicial':
    if topic=='Sumas': a,b=r.randint(1,30),r.randint(1,30);ans=a+b
    elif topic=='Restas': a=r.randint(10,40);b=r.randint(1,a);ans=a-b
    elif topic=='Divisiones': b=r.randint(2,5);ans=r.randint(1,5);a=b*ans
    else: a,b=r.randint(2,5),r.randint(2,5);ans=a*b
   elif level=='Avanzada':
    if topic=='Sumas': a,b=r.randint(100,999),r.randint(100,999);ans=a+b
    elif topic=='Restas': a=r.randint(100,999);b=r.randint(50,a);ans=a-b
    elif topic=='Multiplicaciones': a,b=r.randint(100,999),r.randint(2,9);ans=a*b
    elif topic=='Divisiones': b=r.randint(2,9);ans=r.randint(10,30);a=b*ans
    else: a,b=r.randint(6,10),r.randint(6,10);ans=a*b
   qs.append((f'{a} {op} {b} = ?',str(ans),None))
 return passage,[(q,a,r.sample(o,len(o)) if o else None) for q,a,o in qs]

def suggested(t):
 title=t['title'].lower(); subject=t['subject']; found=[]
 for topic,keys in [('Sustantivos',['sustantiv','clasificar']),('Adjetivos',['adjetiv','clasificar']),('Sílaba tónica',['sílaba','silaba']),('Comprensión lectora',['comprensión','cuento','leer','lectura']),('Sumas',['suma']),('Restas',['resta']),('Tablas de multiplicar',['tabla']),('Multiplicaciones',['multiplicacion','multiplicación']),('Divisiones',['divisi'])]:
  if any(k in title for k in keys):found.append(topic)
 return found or (list(LESSONS)[:4] if subject=='Lengua' else list(LESSONS)[4:] if subject=='Matemáticas' else ['Comprensión lectora'] if subject=='Lectura' else list(LESSONS))
