#!/usr/bin/env python3
"""Generate and test 50 educational repositories; publish only on explicit request."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import textwrap

PROJECTS = []
def add(name, es, en, source, tests):
    PROJECTS.append((name, es, en, textwrap.dedent(source).strip(), textwrap.dedent(tests).strip()))

add('hola-mundo-python','Saludo configurable y normalización de nombres.','Configurable greeting and name normalization.', '''
def saludo(nombre='Mundo'):
    return f'Hola, {nombre.strip() or "Mundo"}!'
''','''assert saludo(' Ana ') == 'Hola, Ana!'
assert saludo('') == 'Hola, Mundo!' ''')
add('calculadora-basica','Operaciones aritméticas con validación.','Arithmetic with input validation.', '''
import operator

def calcular(a, b, op):
    operaciones = {'+':operator.add, '-':operator.sub, '*':operator.mul, '/':operator.truediv}
    if op not in operaciones: raise ValueError('Operación desconocida')
    return operaciones[op](a, b)
''','''assert calcular(4, 2, '/') == 2
assert calcular(3, 5, '+') == 8
try: calcular(1, 0, '/')
except ZeroDivisionError: pass
else: raise AssertionError('División por cero')''')
add('conversor-monedas','Conversión con tasas proporcionadas por el usuario, no tasas en vivo.','Currency conversion with user-supplied rates, not live quotes.', '''
from decimal import Decimal, ROUND_HALF_UP

def convertir(monto, tasa):
    m, t = Decimal(str(monto)), Decimal(str(tasa))
    if m < 0 or t <= 0: raise ValueError('Monto o tasa inválidos')
    return (m*t).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
''','''assert str(convertir('10.25', '4000')) == '41000.00'
assert str(convertir(1, '1.235')) == '1.24' ''')
add('generador-contrasenas','Generación local de contraseñas con aleatoriedad criptográfica.','Local password generation using cryptographic randomness.', '''
import secrets, string

def generar(longitud=16):
    if longitud < 12: raise ValueError('Mínimo 12 caracteres')
    grupos = [string.ascii_lowercase, string.ascii_uppercase, string.digits, '!@#$%&*']
    chars = [secrets.choice(g) for g in grupos]
    chars += [secrets.choice(''.join(grupos)) for _ in range(longitud-4)]
    secrets.SystemRandom().shuffle(chars)
    return ''.join(chars)
''','''p = generar(20)
assert len(p) == 20 and any(c.isdigit() for c in p)
assert any(c.isupper() for c in p) and any(c in '!@#$%&*' for c in p)''')
add('juego-adivinanzas','Lógica de pistas para un juego de números.','Number guessing game feedback.', '''
def pista(objetivo, intento):
    if not (1 <= objetivo <= 100 and 1 <= intento <= 100): raise ValueError('Rango 1-100')
    return 'mayor' if intento < objetivo else 'menor' if intento > objetivo else 'correcto'
''','''assert pista(42, 20) == 'mayor'
assert pista(42, 50) == 'menor'
assert pista(42, 42) == 'correcto' ''')
add('notas-universitarias','Promedio ponderado de notas en escala de 0 a 5.','Weighted grades on a 0–5 scale.', '''
def promedio(notas, pesos):
    if not notas or len(notas)!=len(pesos) or any(not 0<=n<=5 for n in notas) or any(p<0 for p in pesos) or sum(pesos)<=0:
        raise ValueError('Notas o pesos inválidos')
    return sum(n*p for n,p in zip(notas,pesos))/sum(pesos)
''','''assert promedio([4, 5], [1, 1]) == 4.5
assert promedio([3, 5], [3, 1]) == 3.5''')
add('agenda-contactos','Agenda local en memoria con búsqueda sin distinción de mayúsculas.','In-memory address book with case-insensitive search.', '''
class Agenda:
    def __init__(self): self.contactos = {}
    def guardar(self, nombre, telefono):
        if not nombre.strip() or not telefono.strip(): raise ValueError('Campos vacíos')
        self.contactos[nombre.strip().casefold()] = telefono.strip()
    def buscar(self, nombre): return self.contactos.get(nombre.strip().casefold())
    def eliminar(self, nombre): return self.contactos.pop(nombre.strip().casefold(), None)
''','''a=Agenda(); a.guardar('Ana','123')
assert a.buscar(' ANA ') == '123'
assert a.eliminar('ana') == '123' and a.buscar('ana') is None''')
add('conversor-temperaturas','Conversión Celsius, Fahrenheit y Kelvin.','Celsius, Fahrenheit and Kelvin conversion.', '''
def convertir(valor, origen, destino):
    if origen not in 'CFK' or destino not in 'CFK' or len(origen)!=1 or len(destino)!=1: raise ValueError('Unidad inválida')
    c = valor if origen=='C' else (valor-32)*5/9 if origen=='F' else valor-273.15
    if c < -273.15-1e-9: raise ValueError('Debajo del cero absoluto')
    return c if destino=='C' else c*9/5+32 if destino=='F' else c+273.15
''','''assert convertir(0,'C','F') == 32
assert abs(convertir(273.15,'K','C')) < 1e-9''')
add('gestion-estudiantes','Registro académico de ejemplo con identificadores únicos.','Example student registry with unique IDs.', '''
class Registro:
    def __init__(self): self.alumnos = {}
    def agregar(self, codigo, nombre):
        if codigo in self.alumnos or not str(codigo).strip() or not nombre.strip(): raise ValueError('Registro inválido')
        self.alumnos[codigo]=nombre.strip()
    def listar(self): return sorted(self.alumnos.items(), key=lambda x:str(x[0]))
''','''r=Registro(); r.agregar('002','B'); r.agregar('001','A')
assert r.listar()==[('001','A'),('002','B')]
try: r.agregar('001','C')
except ValueError: pass
else: raise AssertionError('Duplicado')''')
add('calculadora-nomina-educativa','Simulación de nómina con tasas configurables; no liquidación legal.','Payroll simulation with configurable rates; not statutory payroll.', '''
from decimal import Decimal

def neto(bruto, deducciones):
    bruto=Decimal(str(bruto)); tasas=[Decimal(str(t)) for t in deducciones]
    if bruto<0 or any(t<0 for t in tasas) or sum(tasas)>1: raise ValueError('Datos inválidos')
    return (bruto*(1-sum(tasas))).quantize(Decimal('0.01'))
''','''assert str(neto(1000,[.04,.04])) == '920.00'
assert str(neto(100,[])) == '100.00' ''')
add('inventario-local','Entradas y salidas de inventario sin permitir existencias negativas.','Stock movements preventing negative inventory.', '''
class Inventario:
    def __init__(self): self.stock={}
    def mover(self, sku, cantidad):
        nuevo=self.stock.get(sku,0)+cantidad
        if not sku or not isinstance(cantidad,int) or nuevo<0: raise ValueError('Movimiento inválido')
        self.stock[sku]=nuevo
        return nuevo
''','''i=Inventario(); assert i.mover('A',10)==10
assert i.mover('A',-3)==7
try: i.mover('A',-8)
except ValueError: pass
else: raise AssertionError('Stock negativo')''')
add('biblioteca-prestamos','Control de préstamos y devoluciones de ejemplares.','Book lending and returns.', '''
class Biblioteca:
    def __init__(self, libros): self.libros=set(libros); self.prestados={}
    def prestar(self, libro, lector):
        if libro not in self.libros or libro in self.prestados or not lector: raise ValueError('Préstamo inválido')
        self.prestados[libro]=lector
    def devolver(self, libro): return self.prestados.pop(libro)
    def disponibles(self): return sorted(self.libros-self.prestados.keys())
''','''b=Biblioteca(['A','B']); b.prestar('A','L1')
assert b.disponibles()==['B']
assert b.devolver('A')=='L1' and b.disponibles()==['A','B']''')
add('generador-web-personal','Generación de una página HTML estática con escape de contenido.','Static HTML page generation with escaped content.', '''
from html import escape

def pagina(nombre, bio):
    return ('<!doctype html><html lang="es"><meta charset="utf-8">'
            '<title>Portafolio</title><main><h1>'+escape(nombre)+'</h1><p>'+escape(bio)+'</p></main></html>')
''','''assert '<h1>Ana</h1>' in pagina('Ana','Estudiante')
assert '&lt;script&gt;' in pagina('<script>','')''')
add('gestor-tareas','Lista de tareas con prioridades y estado.','Task list with priority and completion status.', '''
class Tareas:
    def __init__(self): self.items=[]
    def agregar(self, texto, prioridad=1):
        if not texto.strip() or prioridad not in (1,2,3): raise ValueError('Tarea inválida')
        self.items.append([texto,prioridad,False]); return len(self.items)-1
    def completar(self, idx): self.items[idx][2]=True
    def pendientes(self): return [x[0] for x in sorted(self.items,key=lambda x:-x[1]) if not x[2]]
''','''t=Tareas(); a=t.agregar('A'); t.agregar('B',3)
assert t.pendientes()==['B','A']; t.completar(a); assert t.pendientes()==['B']''')
add('api-usuarios-local','API educativa de consulta de usuarios ficticios, sin datos personales.','Educational read-only API for fictional users.', '''
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

USUARIOS=[{'id':1,'alias':'demo'}]
def respuesta(ruta):
    if ruta=='/users': return 200, USUARIOS
    return 404, {'error':'not found'}
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, data=respuesta(self.path)
        body=json.dumps(data).encode(); self.send_response(status)
        self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(body)
def servir(): HTTPServer(('127.0.0.1',8000), Handler).serve_forever()
''','''assert respuesta('/users')[0]==200
assert respuesta('/otro')[0]==404''')
add('factura-educativa','Total de factura con impuesto configurable y aritmética decimal.','Invoice totals with configurable tax and decimal arithmetic.', '''
from decimal import Decimal, ROUND_HALF_UP

def total(items, impuesto='0'):
    tasa=Decimal(str(impuesto)); valores=[(Decimal(str(p)),q) for p,q in items]
    if tasa<0 or any(p<0 or q<0 or not isinstance(q,int) for p,q in valores): raise ValueError('Datos inválidos')
    return (sum((p*q for p,q in valores),Decimal(0))*(1+tasa)).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
''','''assert str(total([('12.50',2)],'.19'))=='29.75'
assert str(total([]))=='0.00' ''')
add('reservas-horarios','Detección de cruces entre intervalos de reservas.','Booking interval overlap detection.', '''
def reservar(agenda, inicio, fin):
    if inicio>=fin or any(inicio<b and a<fin for a,b in agenda): return False
    agenda.append((inicio,fin)); agenda.sort(); return True
''','''a=[]; assert reservar(a,9,11)
assert not reservar(a,10,12)
assert reservar(a,11,12)''')
add('base-datos-universitaria','Consultas parametrizadas y esquema relacional en SQLite.','Parameterized queries and relational schema in SQLite.', '''
import sqlite3

def crear():
    db=sqlite3.connect(':memory:'); db.execute('PRAGMA foreign_keys=ON')
    db.executescript('CREATE TABLE alumnos(id INTEGER PRIMARY KEY, nombre TEXT NOT NULL); CREATE TABLE cursos(id INTEGER PRIMARY KEY, nombre TEXT NOT NULL); CREATE TABLE matriculas(alumno INTEGER REFERENCES alumnos(id), curso INTEGER REFERENCES cursos(id), PRIMARY KEY(alumno,curso));')
    return db

def cursos(db, alumno):
    return db.execute('SELECT c.nombre FROM cursos c JOIN matriculas m ON c.id=m.curso WHERE m.alumno=? ORDER BY c.nombre',(alumno,)).fetchall()
''','''db=crear(); db.execute("INSERT INTO alumnos VALUES(1,'A')"); db.execute("INSERT INTO cursos VALUES(1,'Python')"); db.execute('INSERT INTO matriculas VALUES(1,1)')
assert cursos(db,1)==[('Python',)] and cursos(db,2)==[]; db.close()''')
add('chat-local-simulador','Cola local de mensajes, sin red ni almacenamiento de datos reales.','Local message queue without networking or real personal data.', '''
from collections import deque
class Chat:
    def __init__(self): self.cola=deque()
    def enviar(self, alias, texto):
        if not alias or not texto.strip(): raise ValueError('Mensaje vacío')
        self.cola.append((alias,texto))
    def recibir(self): return self.cola.popleft() if self.cola else None
''','''c=Chat(); c.enviar('A','Hola'); c.enviar('B','Bien')
assert c.recibir()==('A','Hola') and c.recibir()==('B','Bien') and c.recibir() is None''')
add('control-asistencia','Cálculo de asistencia y registro único por sesión.','Attendance percentage and unique session tracking.', '''
class Asistencia:
    def __init__(self): self.sesiones={}
    def registrar(self, sesion, presentes): self.sesiones[sesion]=set(presentes)
    def porcentaje(self, alumno): return 100*sum(alumno in p for p in self.sesiones.values())/len(self.sesiones) if self.sesiones else 0
''','''a=Asistencia(); a.registrar(1,['A','A']); a.registrar(2,['B'])
assert a.porcentaje('A')==50 and a.porcentaje('B')==50''')
add('evaluador-contrasenas','Evaluación orientativa local de longitud y patrones; no garantiza seguridad.','Local heuristic password assessment; not a security guarantee.', '''
def evaluar(texto):
    avisos=[]
    if len(texto)<15: avisos.append('longitud inferior a 15')
    if texto.casefold() in {'password','123456789012345','qwerty','contrasena'}: avisos.append('patrón común')
    if len(set(texto))<5: avisos.append('poca diversidad')
    return avisos
''','''assert evaluar('password')
assert evaluar('una frase larga y variada')==[]''')
add('codificacion-base64','Codificación reversible de texto; Base64 no es cifrado.','Reversible text encoding; Base64 is not encryption.', '''
import base64

def codificar(texto): return base64.b64encode(texto.encode('utf-8')).decode('ascii')
def decodificar(texto): return base64.b64decode(texto,validate=True).decode('utf-8')
''','''assert decodificar(codificar('Hola, ñ'))=='Hola, ñ'
assert codificar('abc')=='YWJj' ''')
add('verificador-sha256','Cálculo y comparación de huellas SHA-256 de archivos.','Compute and compare SHA-256 file digests.', '''
import hashlib, hmac

def huella(ruta):
    h=hashlib.sha256()
    with open(ruta,'rb') as f:
        for bloque in iter(lambda:f.read(65536),b''): h.update(bloque)
    return h.hexdigest()
def verificar(ruta, esperado): return hmac.compare_digest(huella(ruta),esperado.lower())
''','''import tempfile, pathlib
with tempfile.TemporaryDirectory() as d:
    p=pathlib.Path(d)/'a'; p.write_bytes(b'abc')
    assert verificar(p,'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')
    p.write_bytes(b'abd'); assert not verificar(p,'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')''')
add('analizador-registros','Conteo de niveles de registros sintéticos con formato simple.','Count log severity levels in synthetic logs.', '''
from collections import Counter

def resumen(lineas):
    conteo=Counter()
    for linea in lineas:
        partes=linea.split(maxsplit=1)
        if partes: conteo[partes[0] if partes[0] in ('INFO','WARN','ERROR') else 'UNKNOWN']+=1
    return dict(conteo)
''','''assert resumen(['INFO inicio','ERROR fallo','ERROR otro',''])=={'INFO':1,'ERROR':2}
assert resumen(['x'])=={'UNKNOWN':1}''')
add('indicadores-phishing','Identificación orientativa de señales de riesgo en URLs; no visita enlaces.','Heuristic URL warning indicators; never visits links.', '''
from urllib.parse import urlsplit
import ipaddress

def indicadores(url):
    u=urlsplit(url); host=u.hostname or ''; r=[]
    if u.scheme!='https': r.append('sin HTTPS')
    if u.username is not None: r.append('credenciales en URL')
    if not host: r.append('sin dominio')
    try: ipaddress.ip_address(host); r.append('IP literal')
    except ValueError: pass
    if 'xn--' in host: r.append('dominio internacionalizado: revisar')
    return r
''','''assert indicadores('https://example.org')==[]
assert 'IP literal' in indicadores('http://192.0.2.1')
assert 'credenciales en URL' in indicadores('https://a@example.org')''')
add('auditor-permisos-local','Lectura de permisos POSIX sin modificar archivos.','Read POSIX permissions without modifying files.', '''
import stat

def evaluar_modo(modo):
    return {'otros_escriben':bool(modo & stat.S_IWOTH),'otros_leen':bool(modo & stat.S_IROTH),'ejecutable':bool(modo & 0o111)}
def auditar(ruta):
    from pathlib import Path
    return evaluar_modo(Path(ruta).stat().st_mode)
''','''assert evaluar_modo(0o644)=={'otros_escriben':False,'otros_leen':True,'ejecutable':False}
assert evaluar_modo(0o777)['otros_escriben']''')
add('autenticacion-hash-demo','Hash de contraseñas con PBKDF2, sal aleatoria y comparación constante; demostración, no sistema completo.','Salted PBKDF2 password hashing demonstration, not a complete authentication system.', '''
import hashlib, secrets, hmac
ITERACIONES=600_000

def registrar(clave):
    sal=secrets.token_bytes(16)
    return sal, hashlib.pbkdf2_hmac('sha256',clave.encode(),sal,ITERACIONES)
def comprobar(clave, registro):
    sal, esperado=registro
    actual=hashlib.pbkdf2_hmac('sha256',clave.encode(),sal,ITERACIONES)
    return hmac.compare_digest(actual,esperado)
''','''r=registrar('demo de contraseña larga')
assert comprobar('demo de contraseña larga',r) and not comprobar('otra',r)
assert registrar('demo de contraseña larga')[0]!=r[0]''')
add('validador-codigo-ean','Cálculo y validación del dígito de control EAN-13.','EAN-13 barcode check digit calculation and validation.', '''
def digito(base):
    if len(base)!=12 or not base.isascii() or not base.isdigit(): raise ValueError('Se necesitan 12 dígitos ASCII')
    return str((-sum(int(c)*(1 if i%2==0 else 3) for i,c in enumerate(base)))%10)
def validar(codigo):
    return len(codigo)==13 and codigo.isascii() and codigo.isdigit() and digito(codigo[:12])==codigo[-1]
''','''assert digito('400638133393')=='1'
assert validar('4006381333931') and not validar('4006381333932')''')
add('matriz-riesgos-educativa','Matriz de probabilidad e impacto 1–5; criterios ilustrativos, no certificación ISO.','Illustrative probability and impact matrix, not ISO certification.', '''
def riesgo(probabilidad, impacto):
    if not 1<=probabilidad<=5 or not 1<=impacto<=5: raise ValueError('Escala 1-5')
    valor=probabilidad*impacto
    return valor, 'alto' if valor>=15 else 'medio' if valor>=6 else 'bajo'
''','''assert riesgo(5,4)==(20,'alto')
assert riesgo(2,3)==(6,'medio') and riesgo(1,1)==(1,'bajo')''')
add('vigencia-certificados-demo','Días restantes hasta una fecha de expiración suministrada; no valida certificados TLS.','Days until a supplied expiry date; does not validate TLS certificates.', '''
from datetime import date

def estado(expira, hoy):
    dias=(date.fromisoformat(expira)-date.fromisoformat(hoy)).days
    return dias, 'vencido' if dias<0 else 'renovar' if dias<=30 else 'vigente'
''','''assert estado('2027-01-01','2026-12-01')==(31,'vigente')
assert estado('2026-12-01','2026-12-02')==(-1,'vencido')''')
add('deteccion-regiones-binarias','Componentes conectados en imágenes binarias sintéticas, sin modelos entrenados.','Connected components in synthetic binary images, without trained models.', '''
def regiones(img):
    if not img or not img[0]: return []
    h,w=len(img),len(img[0]); vistos=set(); salida=[]
    if any(len(r)!=w for r in img): raise ValueError('Matriz irregular')
    for y in range(h):
        for x in range(w):
            if not img[y][x] or (x,y) in vistos: continue
            pila=[(x,y)]; vistos.add((x,y)); grupo=[]
            while pila:
                a,b=pila.pop(); grupo.append((a,b))
                for c,d in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                    if 0<=c<w and 0<=d<h and img[d][c] and (c,d) not in vistos:
                        vistos.add((c,d)); pila.append((c,d))
            xs,ys=zip(*grupo); salida.append((min(xs),min(ys),max(xs),max(ys)))
    return salida
''','''assert regiones([[1,1,0],[0,0,0],[0,0,1]])==[(0,0,1,0),(2,2,2,2)]
assert regiones([[0]])==[]''')
add('clasificador-knn','Clasificación KNN de vectores pequeños con distancia euclidiana.','K-nearest neighbors classification on small vectors.', '''
from collections import Counter

def predecir(datos, punto, k=3):
    if not 1<=k<=len(datos) or any(len(x)!=len(punto) for x,_ in datos): raise ValueError('Datos inválidos')
    cercanos=sorted(datos,key=lambda par:sum((a-b)**2 for a,b in zip(par[0],punto)))[:k]
    return Counter(etiqueta for _,etiqueta in cercanos).most_common(1)[0][0]
''','''d=[([0,0],'A'),([1,0],'A'),([9,9],'B')]
assert predecir(d,[.2,0],1)=='A' and predecir(d,[9,8],1)=='B' ''')
add('conteo-cruce-linea-demo','Conteo por cruce de línea usando posiciones e IDs sintéticos, sin detección real de personas.','Line crossing counts using synthetic IDs and positions; no real person detection.', '''
class Contador:
    def __init__(self,linea): self.linea=linea; self.lados={}; self.entradas=0; self.salidas=0
    def observar(self,identificador,x):
        lado=1 if x>self.linea else -1 if x<self.linea else 0
        if not lado: return
        previo=self.lados.get(identificador)
        if previo==-1 and lado==1: self.entradas+=1
        if previo==1 and lado==-1: self.salidas+=1
        self.lados[identificador]=lado
''','''c=Contador(10); c.observar('a',5); c.observar('a',10); c.observar('a',12); c.observar('a',13); c.observar('a',3)
assert (c.entradas,c.salidas)==(1,1)''')
add('normalizador-texto-ocr','Limpieza de texto extraído por OCR; no realiza OCR de imágenes.','Cleanup of OCR-extracted text; does not perform image OCR.', '''
import re, unicodedata

def normalizar(texto):
    texto=unicodedata.normalize('NFKC',texto)
    texto=re.sub(r'(?<=\\w)-\\s*\\n\\s*(?=\\w)','',texto)
    return ' '.join(texto.split())
''','''assert normalizar('segu-\\nridad   digital')=='seguridad digital'
assert normalizar('  Hola\\t mundo  ')=='Hola mundo' ''')
add('perceptron-desde-cero','Entrenamiento de un perceptrón binario sobre datos AND.','Train a binary perceptron on AND data.', '''
def entrenar(datos, epocas=50):
    w=[0.0]*len(datos[0][0]); b=0.0
    for _ in range(epocas):
        for x,y in datos:
            error=y-int(sum(a*c for a,c in zip(w,x))+b>=0)
            w=[a+error*c for a,c in zip(w,x)]; b+=error
    return w,b
def predecir(modelo,x):
    w,b=modelo; return int(sum(a*c for a,c in zip(w,x))+b>=0)
''','''d=[([0,0],0),([0,1],0),([1,0],0),([1,1],1)]; m=entrenar(d)
assert [predecir(m,x) for x,_ in d]==[y for _,y in d]''')
add('clasificador-colores-rgb','Clasificación de colores por distancia RGB a una paleta pequeña.','RGB color classification using a small reference palette.', '''
PALETA={'rojo':(255,0,0),'verde':(0,255,0),'azul':(0,0,255),'blanco':(255,255,255),'negro':(0,0,0)}
def color(rgb):
    if len(rgb)!=3 or any(not 0<=v<=255 for v in rgb): raise ValueError('RGB inválido')
    return min(PALETA,key=lambda k:sum((a-b)**2 for a,b in zip(rgb,PALETA[k])))
''','''assert color((240,5,5))=='rojo'
assert color((5,10,245))=='azul' ''')
add('sentimiento-lexico-demo','Clasificación experimental por léxico pequeño en español; no comprende contexto.','Experimental Spanish lexicon classification; no contextual understanding.', '''
import re
POSITIVOS={'bien','excelente','feliz','bueno'}; NEGATIVOS={'mal','terrible','triste','malo'}
def sentimiento(texto):
    palabras=re.findall(r'\\w+',texto.casefold()); n=sum((p in POSITIVOS)-(p in NEGATIVOS) for p in palabras)
    return 'positivo' if n>0 else 'negativo' if n<0 else 'neutral'
''','''assert sentimiento('excelente y bueno')=='positivo'
assert sentimiento('terrible')=='negativo' and sentimiento('hola')=='neutral' ''')
add('chatbot-universitario-demo','Chatbot por palabras clave con respuestas ficticias, sin datos institucionales.','Keyword chatbot with fictional answers, no institutional data.', '''
RESPUESTAS={'horario':'Consulta el horario en tu portal académico.','matricula':'Consulta el proceso con registro académico.','biblioteca':'Verifica el catálogo de tu biblioteca.'}
def responder(mensaje):
    for clave,respuesta in RESPUESTAS.items():
        if clave in mensaje.casefold(): return respuesta
    return 'Consulta con tu institución.'
''','''assert responder('HORARIO de clases').startswith('Consulta el horario')
assert responder('otro')=='Consulta con tu institución.' ''')
add('clasificador-patrones-binarios','Comparación de patrones binarios pequeños con distancia Hamming; no OCR manuscrito.','Small binary pattern classification using Hamming distance; not handwriting OCR.', '''
PATRONES={'0':'111101101101111','1':'010110010010111','2':'111001111100111'}
def reconocer(bits):
    if len(bits)!=15 or set(bits)-{'0','1'}: raise ValueError('Patrón 3x5 requerido')
    return min(PATRONES,key=lambda k:sum(a!=b for a,b in zip(bits,PATRONES[k])))
''','''assert reconocer(PATRONES['2'])=='2'
assert reconocer('011101101101111')=='0' ''')
add('nitidez-imagen-demo','Puntuación de variación de píxeles en una matriz gris sintética; no umbral universal.','Pixel variation score for synthetic grayscale arrays; no universal threshold.', '''
def nitidez(img):
    if not img or not img[0] or any(len(r)!=len(img[0]) for r in img): raise ValueError('Matriz inválida')
    dif=[abs(a-b) for fila in img for a,b in zip(fila,fila[1:])]
    dif += [abs(a-b) for f,g in zip(img,img[1:]) for a,b in zip(f,g)]
    return sum(dif)/len(dif) if dif else 0
''','''assert nitidez([[50,50],[50,50]])==0
assert nitidez([[0,255],[255,0]])==255''')
add('cadena-custodia-demo','Registro encadenado por hashes con datos ficticios; no sustituye cadena de custodia legal.','Hash-chained fictional evidence log; not a legal chain of custody.', '''
import hashlib,json

def hash_evento(evento): return hashlib.sha256(json.dumps(evento,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def agregar(cadena, identificador, accion):
    e={'id':identificador,'accion':accion,'prev':cadena[-1]['hash'] if cadena else 'GENESIS'}
    cadena.append({**e,'hash':hash_evento(e)})
def verificar(cadena):
    prev='GENESIS'
    for e in cadena:
        copia={k:v for k,v in e.items() if k!='hash'}
        if e.get('prev')!=prev or e.get('hash')!=hash_evento(copia): return False
        prev=e['hash']
    return True
''','''c=[]; agregar(c,'E1','recepción'); agregar(c,'E1','traslado'); assert verificar(c)
c[0]['accion']='cambio'; assert not verificar(c)''')
add('generador-informes-seguridad','Plantilla Markdown para incidentes ficticios y hechos observados.','Markdown report template for fictional incidents and observed facts.', '''
def informe(fecha, hechos, acciones):
    if not fecha or not hechos: raise ValueError('Fecha y hechos requeridos')
    return f'# Informe de seguridad\\n\\nFecha: {fecha}\\n\\n## Hechos observados\\n{hechos}\\n\\n## Acciones\\n{acciones}\\n'
''','''r=informe('2026-01-01','Evento de prueba','Verificar')
assert '## Hechos observados' in r and 'Evento de prueba' in r''')
add('manifiesto-evidencias-demo','Manifiesto local de huellas de archivos sintéticos, sin copiar evidencias.','Local checksum manifest for synthetic files, without copying evidence.', '''
from pathlib import Path
import hashlib

def manifiesto(rutas):
    resultado=[]
    for ruta in sorted(map(Path,rutas)):
        with ruta.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
        resultado.append({'nombre':ruta.name,'bytes':ruta.stat().st_size,'sha256':digest})
    return resultado
''','''import tempfile
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'demo'; p.write_bytes(b'abc'); m=manifiesto([p]); assert m[0]['bytes']==3 and len(m[0]['sha256'])==64''')
add('matriz-riesgo-fisico','Priorización educativa con amenaza, exposición y consecuencia; no evaluación de sitio real.','Educational threat, exposure and consequence prioritization.', '''
def priorizar(items):
    resultado=[]
    for nombre,a,e,c in items:
        if any(not 1<=v<=5 for v in (a,e,c)): raise ValueError('Escala 1-5')
        resultado.append((nombre,a*e*c))
    return sorted(resultado,key=lambda x:(-x[1],x[0]))
''','''assert priorizar([('A',1,2,3),('B',4,3,2)])==[('B',24),('A',6)]
assert priorizar([])==[]''')
add('indicadores-monitoreo','Cálculo de proporciones de alertas y tiempo medio de revisión usando datos ficticios.','Alert ratios and mean review time from fictional records.', '''
def indicadores(eventos):
    if not eventos: return {'total':0,'falsas_pct':0,'revision_media_s':0}
    if any(t<0 for _,t in eventos): raise ValueError('Tiempo inválido')
    return {'total':len(eventos),'falsas_pct':100*sum(falsa for falsa,_ in eventos)/len(eventos),'revision_media_s':sum(t for _,t in eventos)/len(eventos)}
''','''assert indicadores([(True,20),(False,40)])=={'total':2,'falsas_pct':50,'revision_media_s':30}
assert indicadores([])['total']==0''')
add('programador-turnos-demo','Rotación ilustrativa de turnos, sin validar jornada legal ni descansos.','Illustrative shift rotation; does not validate labor law or rest.', '''
def rotacion(personas, semanas):
    if len(set(personas))!=len(personas) or not personas or semanas<0: raise ValueError('Datos inválidos')
    return [personas[i%len(personas):]+personas[:i%len(personas)] for i in range(semanas)]
''','''assert rotacion(['A','B','C'],3)==[['A','B','C'],['B','C','A'],['C','A','B']]
assert rotacion(['A'],0)==[]''')
add('disponibilidad-cctv-demo','Indicador de disponibilidad con tiempos agregados ficticios; no consulta cámaras.','Availability metric from fictional aggregate times; does not contact cameras.', '''
def disponibilidad(total_minutos, caida_minutos):
    if total_minutos<=0 or not 0<=caida_minutos<=total_minutos: raise ValueError('Duración inválida')
    return 100*(total_minutos-caida_minutos)/total_minutos
''','''assert disponibilidad(100,5)==95
assert disponibilidad(60,60)==0''')
add('gestor-incidentes-demo','Flujo de estados de incidentes ficticios con transiciones explícitas.','Fictional incident workflow with explicit state transitions.', '''
TRANSICIONES={'abierto':{'revision'},'revision':{'cerrado','abierto'},'cerrado':set()}
def cambiar(actual,nuevo):
    if nuevo not in TRANSICIONES.get(actual,set()): raise ValueError('Transición inválida')
    return nuevo
''','''assert cambiar('abierto','revision')=='revision'
try: cambiar('abierto','cerrado')
except ValueError: pass
else: raise AssertionError('Transición inválida')''')
add('geometria-camara-demo','Estimación geométrica de ancho de escena en un ejemplo abstracto; no diseño de seguridad real.','Abstract scene-width geometry; not a real security design.', '''
import math

def ancho(distancia, angulo):
    if distancia<0 or not 0<angulo<180: raise ValueError('Geometría inválida')
    return 2*distancia*math.tan(math.radians(angulo)/2)
''','''assert abs(ancho(10,90)-20)<1e-9
assert ancho(0,60)==0''')
add('registro-visitas-demo','Registro ficticio de visitas por alias, con cierre y validación de horarios.','Fictional visit tracking with aliases and time validation.', '''
class Visitas:
    def __init__(self): self.activas={}; self.cerradas=[]
    def ingresar(self, alias, hora):
        if not alias or alias in self.activas: raise ValueError('Ingreso inválido')
        self.activas[alias]=hora
    def salir(self, alias, hora):
        inicio=self.activas[alias]
        if hora<inicio: raise ValueError('Hora inválida')
        self.activas.pop(alias); self.cerradas.append((alias,inicio,hora)); return hora-inicio
''','''v=Visitas(); v.ingresar('demo',9); assert v.salir('demo',11)==2
assert v.activas=={} and v.cerradas==[('demo',9,11)]''')

LICENSE = '''MIT License

Copyright (c) 2026 Educational project contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
'''


def run(args, **kwargs):
    return subprocess.run(args, check=True, text=True, **kwargs)


def build(root):
    root.mkdir(parents=True, exist_ok=True)
    for name, es, en, source, tests in PROJECTS:
        folder=root/name
        if folder.exists():
            raise FileExistsError(f'{folder} ya existe; usa una carpeta nueva para generar')
        folder.mkdir()
        (folder/'main.py').write_text('"""'+en.replace('"','')+'"""\n\n'+source+'\n',encoding='utf-8')
        (folder/'test_main.py').write_text('from main import *\n\n'+tests+'\n\nprint("PASS: '+name+'")\n',encoding='utf-8')
        (folder/'README.md').write_text(f'''# {name}

## Español
{es}

Proyecto educativo independiente para practicar programación. Usa Python 3.11+ y su biblioteca estándar. No usa datos de clientes ni sistemas de producción. El ejemplo de uso se encuentra en `test_main.py`, que también ejecuta comprobaciones básicas.

```sh
python test_main.py
```

Consulta `main.py` para revisar y ampliar la implementación. Es un prototipo didáctico; no implica validación para producción.

## English
{en}

Independent educational project using Python 3.11+ and the standard library. Run `python test_main.py` for basic executable examples. See `main.py` for implementation details. Not production-validated.

## License
MIT. See `LICENSE`.
''',encoding='utf-8')
        (folder/'LICENSE').write_text(LICENSE,encoding='utf-8')
        (folder/'.gitignore').write_text('__pycache__/\n*.pyc\n.venv/\n.env\n',encoding='utf-8')
    (root/'manifest.json').write_text(json.dumps([{'name':n,'description':e} for n,e,*_ in PROJECTS],ensure_ascii=False,indent=2),encoding='utf-8')


def test(root):
    for name,*_ in PROJECTS:
        run([sys.executable,'-B','test_main.py'],cwd=root/name)


def publish(root, owner, selected):
    # Use the user's explicitly authenticated gh session, not Codespaces' scoped token.
    env=os.environ.copy()
    if env.get('GITHUB_ACTIONS') != 'true':
        env.pop('GH_TOKEN',None); env.pop('GITHUB_TOKEN',None)
    if not shutil.which('gh') or not shutil.which('git'):
        raise RuntimeError('Se requiere GitHub CLI (gh) y git')
    user=run(['gh','api','user','--jq','.login'],env=env,capture_output=True).stdout.strip()
    if user.casefold()!=owner.casefold(): raise RuntimeError(f'Cuenta inesperada: {user}; se esperaba {owner}')
    # No guessing on 404: inspect all existing repository names through authenticated API.
    existing=set(run(['gh','api','--paginate','user/repos?affiliation=owner&per_page=100','--jq','.[].name'],env=env,capture_output=True).stdout.lower().splitlines())
    results=[]
    for name,es,en,*_ in selected:
        full=f'{owner}/{name}'
        if name.casefold() in existing:
            results.append({'repo':full,'status':'skipped_existing'}); print('OMITIDO:',full,flush=True); continue
        folder=root/name
        try:
            if not (folder/'.git').exists():
                run(['git','init','-b','main'],cwd=folder,env=env)
            # Stage only the intended files, never credentials or incidental files.
            run(['git','add','main.py','test_main.py','README.md','LICENSE','.gitignore'],cwd=folder,env=env)
            if subprocess.run(['git','diff','--cached','--quiet'],cwd=folder,env=env).returncode==1:
                run(['git','commit','-m','Add educational implementation, tests and documentation'],cwd=folder,env=env)
            run(['gh','repo','create',full,'--public','--description',en[:300],'--source',str(folder.resolve()),'--push'],env=env)
            run(['gh','api',f'repos/{full}/contents/main.py','--jq','.sha'],env=env,capture_output=True)
            results.append({'repo':full,'status':'published','url':f'https://github.com/{full}'})
        except subprocess.CalledProcessError as exc:
            results.append({'repo':full,'status':'failed_or_partial','returncode':exc.returncode})
            print('ERROR:',full,'; revisa el estado antes de reintentar',file=sys.stderr)
            (root/'publication-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
            break
        (root/'publication-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print(json.dumps(results,indent=2))
    if any(r['status']=='failed_or_partial' for r in results): sys.exit(1)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',default='portafolio-50-generado')
    p.add_argument('--publish',action='store_true',help='Create PUBLIC repositories on GitHub')
    p.add_argument('--owner',default='jopuentes12282985')
    p.add_argument('--limit',type=int,default=50,help='Number of projects to publish, 1–50')
    p.add_argument('--yes',action='store_true',help='Confirm public creation and MIT license for these educational files')
    args=p.parse_args(); root=Path(args.dir).resolve()
    if len(PROJECTS)!=50 or len({x[0] for x in PROJECTS})!=50: raise RuntimeError('Manifest invalid')
    if not 1<=args.limit<=50: p.error('--limit must be 1–50')
    if args.publish and not args.yes: p.error('Publication requires explicit --yes confirmation')
    if not root.exists(): build(root)
    else:
        expected=[{'name':n,'description':e} for n,e,*_ in PROJECTS]
        if not (root/'manifest.json').is_file() or json.loads((root/'manifest.json').read_text(encoding='utf-8'))!=expected:
            raise RuntimeError('Existing folder is not this portfolio; choose a new --dir')
    test(root)
    print(f'50 projects verified: {root}',flush=True)
    if args.publish: publish(root,args.owner,PROJECTS[:args.limit])
    else: print('No GitHub changes made. Use --publish --yes only after review.')

if __name__=='__main__': main()
