import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json, io, datetime, html
from model import CRITERIA,DIMENSIONS,level,score
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from PIL import Image as PILImage
st.set_page_config(page_title='EcoRisk Perú',page_icon='🌿',layout='wide')
st.markdown('''<style>.block-container{max-width:1200px;padding-top:2rem} [data-testid="stSidebar"]{border-right:1px solid #d8dfd5} h1,h2,h3{letter-spacing:-.035em} .mast{border-top:5px solid #55764a;border-bottom:1px solid #b9c8b5;padding:18px 0;margin-bottom:22px}.mast small{letter-spacing:.19em;color:#55764a;font-weight:700}.mast h1{font-size:3rem;margin:0;color:#244d42}.mast p{margin:0;color:#65756b}.note{border-left:3px solid #879a65;padding:10px 15px;background:#eef2e8;color:#33483c}</style>''',unsafe_allow_html=True)
PALETTE={'Bajo':'#83ad85','Moderado':'#d5bc65','Alto':'#d68a52','Crítico':'#b64e49'}
if 'records' not in st.session_state: st.session_state.records={}
if 'meta' not in st.session_state: st.session_state.meta={}
if 'photos' not in st.session_state: st.session_state.photos=[]
if 'rev' not in st.session_state: st.session_state.rev=0
if 'demo' not in st.session_state: st.session_state.demo=False
st.sidebar.title('EcoRisk / PE')
st.sidebar.caption('CUADERNO DE CAMPO · 01')
page=st.sidebar.radio('Módulos',['Inicio','Ficha del sitio','Inspección','Diagnóstico','Informe y archivo','Guía de campo'])
records=st.session_state.records; meta=st.session_state.meta
st.sidebar.divider(); st.sidebar.progress(len(records)/30,text=f'{len(records)} de 30 criterios registrados')
if st.session_state.demo: st.sidebar.warning('Modo demostración · datos ficticios')
st.sidebar.caption('Herramienta académica de cribado. No sustituye una evaluación oficial.')
def rows():
    out=[]
    for c in CRITERIA:
        a=records.get(c['id'],{}); status=a.get('status','Pendiente'); r=score(status,a.get('p',1),a.get('s',1))
        out.append({'ID':c['id'],'Dimensión':c['dimension'],'Criterio':c['name'],'Evento':c['event'],'Estado':status,'P':a.get('p') if r is not None else None,'S':a.get('s') if r is not None else None,'Riesgo':r,'Nivel':level(r) if r is not None else 'Sin valorar','Evidencia':a.get('note',''),'Medida':c['action'] if r is not None else ''})
    return pd.DataFrame(out)
def matrix():
    z=[[p*s for s in range(1,6)] for p in range(1,6)]
    fig=go.Figure(go.Heatmap(z=z,x=list(range(1,6)),y=list(range(1,6)),text=z,texttemplate='%{text}',zmin=1,zmax=25,colorscale=[[0,PALETTE['Bajo']],[3/24,PALETTE['Bajo']],[3.01/24,PALETTE['Moderado']],[8/24,PALETTE['Moderado']],[8.01/24,PALETTE['Alto']],[15/24,PALETTE['Alto']],[15.01/24,PALETTE['Crítico']],[1,PALETTE['Crítico']]],showscale=False))
    fig.update_layout(xaxis_title='Severidad',yaxis_title='Probabilidad',height=340,margin=dict(l=10,r=10,t=10,b=10)); return fig
if page=='Inicio':
    st.markdown('<div class="mast"><small>GESTIÓN AMBIENTAL / PERÚ</small><h1>El territorio primero.</h1><p>Diagnóstico preliminar de riesgos en áreas de disposición informal de residuos.</p></div>',unsafe_allow_html=True)
    a,b,c=st.columns(3); a.metric('Criterios',30); b.metric('Dimensiones',6); c.metric('Escala de riesgo','1–25')
    st.subheader('Una visita, un registro, una decisión informada')
    st.write('Identifica peligros, documenta evidencias, valora escenarios y ordena las medidas de intervención. El resultado no acredita contaminación ni cumplimiento legal.')
    for i,(t,d) in enumerate([('Ficha','Describe el sitio y sus receptores.'),('Inspección','Registra observaciones y justifica cada valoración.'),('Diagnóstico','Identifica prioridades sin ocultar riesgos críticos.'),('Informe','Exporta resultados y conserva el expediente.')],1): st.markdown(f'**0{i} / {t}** — {d}')
    if st.button('Cargar caso didáctico ficticio'):
        st.session_state.records={c['id']:{'status':'Observado' if i%4!=0 else 'No observado','p':i%5+1,'s':(i+2)%5+1,'note':'Ejemplo ficticio para practicar la valoración.'} for i,c in enumerate(CRITERIA)}; st.session_state.meta={'nombre':'Caso demostrativo (ficticio)','region':'Tacna','fecha':str(datetime.date.today())}; st.session_state.photos=[]; st.session_state.demo=True; st.session_state.rev+=1; st.rerun()
    if st.button('Iniciar expediente vacío'):
        st.session_state.records={}; st.session_state.meta={}; st.session_state.photos=[]; st.session_state.demo=False; st.session_state.rev+=1; st.rerun()
elif page=='Ficha del sitio':
    st.header('01 / Ficha del sitio')
    with st.form('site'):
        a,b=st.columns(2)
        fields={}
        for i,(k,label) in enumerate([('nombre','Nombre del sitio'),('region','Departamento'),('distrito','Distrito / provincia'),('evaluador','Evaluador'),('fecha','Fecha de visita (AAAA-MM-DD)'),('area','Área estimada y método'),('lat','Latitud decimal'),('lon','Longitud decimal')]):
            fields[k]=(a if i%2==0 else b).text_input(label,value=meta.get(k,str(datetime.date.today()) if k=='fecha' else ''))
        fields['contexto']=st.text_area('Contexto, receptores y limitaciones',value=meta.get('contexto',''))
        if st.form_submit_button('Guardar ficha'):
            try:
                if fields['lat'] or fields['lon']:
                    assert -90<=float(fields['lat'])<=90 and -180<=float(fields['lon'])<=180
                datetime.date.fromisoformat(fields['fecha']); meta.update(fields); st.success('Ficha guardada')
            except (ValueError,AssertionError): st.error('Revisa las coordenadas y la fecha.')
    if meta.get('lat') and meta.get('lon'): st.map(pd.DataFrame([{'lat':float(meta['lat']),'lon':float(meta['lon'])}]))
    uploads=st.file_uploader('Fotografías del sitio (JPG/PNG)',type=['jpg','jpeg','png'],accept_multiple_files=True)
    if st.button('Guardar fotografías seleccionadas'):
        for f in uploads:
            try:
                im=PILImage.open(f); im.thumbnail((1600,1600)); buf=io.BytesIO(); im.convert('RGB').save(buf,format='JPEG',quality=85); st.session_state.photos.append((f.name,buf.getvalue()))
            except Exception: st.error(f'Imagen inválida: {f.name}')
    for name,data in st.session_state.photos: st.image(data,caption=name,width=260)
    if st.button('Quitar todas las fotografías'): st.session_state.photos=[]; st.rerun()
elif page=='Inspección':
    st.header('02 / Inspección de campo'); st.caption('No observado no equivale a ausencia de riesgo. No verificable conserva la incertidumbre.')
    dim=st.selectbox('Dimensión',list(DIMENSIONS))
    for c in [c for c in CRITERIA if c['dimension']==dim]:
        old=records.get(c['id'],{}); key=f"{st.session_state.rev}_{c['id']}"
        with st.expander(f"{c['id']} / {c['name']}",expanded=True):
            st.caption('Escenario: '+c['event'])
            with st.form('f'+key):
                opts=['Observado','No observado','No verificable','No aplica']; status=st.selectbox('Estado',opts,index=opts.index(old.get('status','No verificable')),key='status'+key)
                a,b=st.columns(2); p=a.select_slider('Probabilidad',options=[1,2,3,4,5],value=old.get('p',3),key='p'+key); s=b.select_slider('Severidad',options=[1,2,3,4,5],value=old.get('s',3),key='s'+key)
                note=st.text_area('Evidencia y justificación (incluye receptor y vía de exposición)',value=old.get('note',''),key='n'+key)
                if st.form_submit_button('Guardar criterio'):
                    if not note.strip(): st.error('Registra una justificación, incluso si no es verificable.')
                    else: records[c['id']]={'status':status,'p':p,'s':s,'note':note}; st.success('Registrado')
            if c['id'] in records and records[c['id']]['status']=='Observado':
                r=records[c['id']]['p']*records[c['id']]['s']; st.write(f'**Valor guardado: {r}/25 · {level(r)}**')
elif page=='Diagnóstico':
    st.header('03 / Lectura de riesgos'); df=rows(); valid=df[df.Riesgo.notna()]; a,b,c=st.columns(3); a.metric('Registrados',f'{len(records)}/30'); b.metric('Críticos',int((valid.Nivel=='Crítico').sum())); c.metric('Prioridad máxima',level(valid.Riesgo.max()) if len(valid) else 'Sin valorar')
    st.info(f'{30-len(records)} pendientes · {(df.Estado=="No verificable").sum()} no verificables. La prioridad máxima no es una clasificación oficial del sitio.')
    a,b=st.columns(2); a.plotly_chart(matrix(),use_container_width=True)
    if len(valid):
        counts=valid.Nivel.value_counts().reindex(list(PALETTE),fill_value=0).rename_axis('Nivel').reset_index(name='Cantidad'); b.plotly_chart(px.bar(counts,x='Nivel',y='Cantidad',color='Nivel',color_discrete_map=PALETTE),use_container_width=True)
        g=valid.groupby('Dimensión').Riesgo.max().reset_index(); st.plotly_chart(px.bar(g,x='Riesgo',y='Dimensión',orientation='h',range_x=[0,25],title='Máximo riesgo observado por dimensión'),use_container_width=True)
    st.subheader('Registro completo'); st.dataframe(df,hide_index=True,use_container_width=True)
    st.subheader('Medidas prioritarias'); st.dataframe(valid.sort_values('Riesgo',ascending=False)[['Criterio','Nivel','Medida']],hide_index=True,use_container_width=True)
elif page=='Informe y archivo':
    st.header('04 / Expediente exportable'); df=rows(); st.write('Los archivos se generan localmente en la sesión. Guarda el expediente JSON para continuar otro día. Las fotografías se incluyen en el PDF, no en el JSON.')
    st.download_button('Descargar matriz CSV',df.to_csv(index=False).encode('utf-8-sig'),'matriz_ecorisk.csv','text/csv')
    st.download_button('Guardar expediente JSON',json.dumps({'meta':meta,'records':records,'demo':st.session_state.demo},ensure_ascii=False,indent=2),'expediente.json','application/json')
    f=st.file_uploader('Restaurar expediente JSON',type='json')
    if f and st.button('Restaurar (reemplaza el expediente actual)'):
        try:
            obj=json.load(f); m=obj['meta']; rr=obj['records']; assert isinstance(m,dict) and all(isinstance(v,str) for v in m.values()); assert isinstance(rr,dict)
            if m.get('lat') or m.get('lon'): assert -90<=float(m['lat'])<=90 and -180<=float(m['lon'])<=180
            for k,v in rr.items(): assert k in {c['id'] for c in CRITERIA} and v['status'] in ['Observado','No observado','No verificable','No aplica'] and type(v['p'])==int and type(v['s'])==int and 1<=v['p']<=5 and 1<=v['s']<=5 and isinstance(v['note'],str)
            st.session_state.meta=m; st.session_state.records=rr; st.session_state.demo=bool(obj.get('demo')); st.session_state.photos=[]; st.session_state.rev+=1; st.rerun()
        except Exception: st.error('Expediente inválido.')
    if st.button('Preparar informe PDF'):
        buf=io.BytesIO(); styles=getSampleStyleSheet(); story=[]
        def para(t,style='BodyText'): return Paragraph(html.escape(str(t)),styles[style])
        story.extend([para('EcoRisk Perú / Informe de campo','Title'),para('DEMOSTRACIÓN FICTICIA' if st.session_state.demo else 'Diagnóstico preliminar'),para('Metodología académica no validada; no acredita contaminación ni sustituye fiscalización.')])
        for k,v in meta.items(): story.append(para(f'{k}: {v}'))
        story.append(para(f'Criterios registrados: {len(records)}/30','Heading2'))
        for _,r in df.iterrows():
            story.extend([para(f"{r['ID']} / {r['Criterio']} — {r['Estado']}",'Heading3'),para(f"Riesgo: {r['Riesgo']:.0f}/25 ({r['Nivel']})" if pd.notna(r['Riesgo']) else 'Sin valoración'),para('Evidencia: '+r['Evidencia']),para('Medida: '+r['Medida'])] if r['Medida'] else [para(f"{r['ID']} / {r['Criterio']} — {r['Estado']}"),para(r['Evidencia'])])
        for name,data in st.session_state.photos:
            im=Image(io.BytesIO(data)); scale=min(440/im.imageWidth,320/im.imageHeight); im.drawWidth=im.imageWidth*scale; im.drawHeight=im.imageHeight*scale; story.extend([para(name),im,Spacer(1,10)])
        SimpleDocTemplate(buf).build(story); st.session_state.pdf=buf.getvalue()
        st.download_button('Descargar informe PDF',st.session_state.pdf,'informe_ecorisk.pdf','application/pdf')
else:
    st.header('Guía de campo / Aprender haciendo'); st.write('Peligro: fuente de daño. Riesgo: combinación de probabilidad y severidad de un escenario definido. Receptor: persona, ecosistema o recurso expuesto.')
    st.plotly_chart(matrix(),use_container_width=True)
    st.table(pd.DataFrame({'Valor':[1,2,3,4,5],'Probabilidad':['Remota: vía poco plausible','Baja: exposición excepcional','Media: exposición ocasional plausible','Alta: exposición frecuente plausible','Muy alta: exposición continua o recurrente'],'Severidad':['Menor y reversible','Local y limitada','Requiere intervención','Daño grave potencial','Daño muy grave o irreversible potencial']}))
    st.write('R = P × S. Bajo 1–4; moderado 5–9; alto 10–16; crítico 17–25. Escalas ordinales propuestas, sin calibración empírica. No promediar para ocultar un peligro crítico. No observado, no aplica y no verificable no reciben puntuación.')
    st.subheader('Practica la valoración'); p=st.slider('Probabilidad del escenario',1,5,4); s=st.slider('Severidad del escenario',1,5,5); st.metric('Resultado didáctico',f'{p*s} / 25',level(p*s),delta_color='off')
    st.subheader('Seguridad y referencias'); st.write('No ingresar a zonas inestables, con humo, fuego o residuos peligrosos. No manipular residuos ni tomar muestras sin autorización y capacitación. Registrar desde un lugar seguro.')
    st.markdown('Marco de consulta: Ley 28611; Decreto Legislativo 1278 y modificatorias; DS 014-2017-MINAM y modificatorias; ISO 31000 e IEC 31010. Consultar textos vigentes en [SINIA](https://sinia.minam.gob.pe/) y el [OEFA](https://www.gob.pe/oefa). La matriz no reproduce una metodología oficial ni certifica cumplimiento.')
