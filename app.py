"""Observatório do abandono escolar — interface interativa Streamlit.
Dados descritivos reais e resultados experimentais preservados. Não retreina modelos.
"""
from io import BytesIO
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from analytics import (ROOT, DATA, MEDIA, RISKS, CONFIGS, DIMENSIONS, FACTORS,
    base, table, label, br, pct, summary, select_base, bins_summary, correlations,
    cohort, risk_transition, predictions_validate)

st.set_page_config(page_title='Observatório | Abandono escolar',page_icon='◼',layout='wide',initial_sidebar_state='expanded')
INK='#12182B'; NAVY=INK; TEAL='#2F6BFF'; AQUA='#12A5E0'; BLUE=INK; GOLD='#FFB020'; RED='#FF4F5A'; GRAY='#8A8F98'; ON='#FFFFFF'
BASE_COLORS=['#FF5A4F','#12182B','#FFB020','#12A56F','#F0457E','#2F6BFF','#6D4AFF','#12A5E0']
PAL=['#2F6BFF']+BASE_COLORS[:6]
RC={'Baixo':'#12A56F','Médio':'#FFB020','Alto':'#FF4F5A'}
REGION_COLORS={'Norte':'#12A56F','Nordeste':'#FFB020','Centro-Oeste':'#6D4AFF','Sudeste':'#2F6BFF','Sul':'#FF4F5A'}
SERIF='Space Grotesk, Arial, sans-serif'
SANS='DM Sans, Segoe UI, Helvetica, Arial, sans-serif'
SEQ=[[0,'#FFFFFF'],[1,'#2F6BFF']]
DIV=[[0,'#FF5A4F'],[.5,'#FFFFFF'],[1,'#2F6BFF']]
SECTIONS=[('#FF5A4F','#FFFFFF'),('#0FA39B','#FFFFFF'),('#6D4AFF','#FFFFFF'),('#FFB020','#12182B'),('#2F6BFF','#FFFFFF'),('#F0457E','#FFFFFF'),('#12A56F','#FFFFFF'),('#FF7A1A','#12182B'),('#12A5E0','#12182B'),('#8BC34A','#12182B')]
def mix(hex_,t=.86):
    h=hex_.lstrip('#');r,g,b=[int(h[i:i+2],16) for i in (0,2,4)]
    return '#%02X%02X%02X'%tuple(round(c+(255-c)*t) for c in (r,g,b))
CSS='''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Grotesk:wght@500;700&display=swap');
:root{--ink:#12182B;--ink2:#38425A;--muted:#6B7488;--bg:#F6F3EC;--sec:#2F6BFF;--on:#fff;--soft:#EAF0FF;
--disp:'Space Grotesk','Arial Black',Arial,sans-serif;--sans:'DM Sans','Segoe UI',Helvetica,Arial,sans-serif;}
html,body,[class*="css"],[data-testid="stAppViewContainer"],.stMarkdown,button,input,select,textarea{font-family:var(--sans);color:var(--ink2);}
.stApp,[data-testid="stAppViewContainer"]{background:var(--bg);}
[data-testid="stHeader"]{background:transparent;}
[data-testid="stToolbar"],[data-testid="stDecoration"],#MainMenu,footer,[data-testid="stSidebarHeader"],[data-testid="stSidebarCollapseButton"],[data-testid="stSidebarCollapsedControl"],[data-testid="stSidebarResizeHandle"]{display:none!important;}
.block-container{padding:1.5rem 2rem 2.5rem;max-width:1560px;}
/* ---------- Menu lateral de ícones ---------- */
section[data-testid="stSidebar"]{width:84px!important;min-width:84px!important;max-width:84px!important;background:var(--ink);border:0;overflow:visible!important;z-index:50;}
section[data-testid="stSidebar"]>div,[data-testid="stSidebarContent"],[data-testid="stSidebarUserContent"]{overflow:visible!important;padding:0!important;}
[data-testid="stSidebarUserContent"]{padding:18px 0 0!important;}
.logo{width:48px;height:48px;margin:0 auto 22px;border-radius:14px;background:var(--sec);color:var(--on);display:flex;align-items:center;justify-content:center;font-family:var(--disp);font-weight:700;font-size:1.35rem;border:2px solid #fff;box-shadow:3px 3px 0 rgba(255,255,255,.25);}
.st-key-page{width:100%;}
.st-key-page [data-testid="stRadio"],.st-key-page>div{width:100%;}
.st-key-page [role="radiogroup"]{gap:10px;display:flex;flex-direction:column;align-items:center;width:100%;}
.st-key-page [data-testid="stRadioOption"]{position:relative;width:52px;height:52px;margin:0 auto;padding:0;border-radius:15px;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:background .12s ease,transform .12s ease;}
.st-key-page [data-testid="stRadioOption"]>div{width:100%;display:flex;justify-content:center;}
.st-key-page [data-testid="stRadioOption"]>div>div:first-child{display:none;}
.st-key-page [data-testid="stRadioOption"] p{margin:0;color:#B7C0D6;font-size:1.55rem;line-height:1;}
.st-key-page [data-testid="stRadioOption"] span{font-size:1.6rem!important;}
.st-key-page [data-testid="stRadioOption"]:hover{background:rgba(255,255,255,.12);transform:scale(1.06);}
.st-key-page [data-testid="stRadioOption"]:hover p{color:#fff;}
.st-key-page [data-testid="stRadioOption"][data-selected="true"]{background:var(--sec);box-shadow:3px 3px 0 rgba(255,255,255,.28);}
.st-key-page [data-testid="stRadioOption"][data-selected="true"] p{color:var(--on);}
.st-key-page [data-testid="stRadioOption"]::after{content:attr(data-tip);position:absolute;left:calc(100% + 14px);top:50%;transform:translateY(-50%);background:#fff;color:var(--ink);border:2px solid var(--ink);box-shadow:3px 3px 0 var(--ink);border-radius:10px;padding:6px 12px;font:700 .82rem var(--disp);white-space:nowrap;opacity:0;pointer-events:none;transition:opacity .12s ease;z-index:999;}
.st-key-page [data-testid="stRadioOption"]:hover::after{opacity:1;}
/* ---------- Cabeçalho da seção ---------- */
.hero{position:relative;overflow:hidden;background:var(--sec);color:var(--on);border:2px solid var(--ink);border-radius:22px;box-shadow:6px 6px 0 var(--ink);padding:20px 30px 22px;margin:0 6px 26px 0;}
.hero .hnum{position:absolute;right:26px;top:50%;transform:translateY(-52%);font:700 8.5rem/1 var(--disp);color:transparent;-webkit-text-stroke:2.5px var(--on);opacity:.42;letter-spacing:-.04em;pointer-events:none;}
.eyebrow{display:inline-block;background:var(--ink);color:#fff;font:700 .68rem var(--disp);letter-spacing:.14em;text-transform:uppercase;padding:5px 12px;border-radius:999px;margin:0 0 12px;}
.hero h1{position:relative;font:700 2.3rem/1.08 var(--disp);letter-spacing:-.03em;color:var(--on);margin:0;padding:0;max-width:76%;}
.hero p{position:relative;font-size:1rem;line-height:1.5;color:var(--on);opacity:.92;margin:9px 0 0;max-width:68%;}
/* ---------- Indicadores ---------- */
[data-testid="stMetric"]{background:#fff;color:var(--ink);border:2px solid var(--ink);border-radius:18px;box-shadow:5px 5px 0 var(--ink);padding:16px 18px 14px;min-height:112px;margin:0 6px 8px 0;}
[data-testid="stColumn"]:nth-child(4n+1) [data-testid="stMetric"]{background:var(--sec);color:var(--on);}
[data-testid="stColumn"]:nth-child(4n+3) [data-testid="stMetric"]{background:var(--ink);color:#fff;}
[data-testid="stColumn"]:nth-child(4n+4) [data-testid="stMetric"]{background:var(--soft);}
[data-testid="stMetric"] *{color:inherit!important;}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] *{font:700 .7rem var(--disp);letter-spacing:.08em;text-transform:uppercase;opacity:.92;white-space:normal!important;overflow:visible!important;text-overflow:clip!important;line-height:1.35;}
[data-testid="stMetricValue"]{font:700 2.2rem/1.1 var(--disp);letter-spacing:-.03em;}
[data-testid="stMetricValue"] div{white-space:normal;}
/* ---------- Painéis ---------- */
[data-testid="stPlotlyChart"],[data-testid="stDataFrame"]{background:#fff;border:2px solid var(--ink);border-radius:18px;box-shadow:5px 5px 0 var(--ink);padding:0;margin:0 6px 12px 0;overflow:hidden;}
[data-testid="stDataFrame"]{padding:6px;}
[data-testid="stPlotlyChart"]>div{width:100%!important;}
[data-testid="stImage"] img{border:2px solid var(--ink);border-radius:16px;box-shadow:5px 5px 0 var(--ink);background:#fff;}
[data-testid="stExpander"]{background:#fff;border:2px solid var(--ink);border-radius:16px;box-shadow:5px 5px 0 var(--ink);margin:0 6px 20px 0;}
[data-testid="stExpander"] details{border:0;}
[data-testid="stExpander"] summary{font:700 .95rem var(--disp);color:var(--ink);}
/* ---------- Tipografia ---------- */
h1,h2,h3,h4{color:var(--ink);}
h2,h3{font-family:var(--disp);font-weight:700;letter-spacing:-.02em;}
h3{font-size:1.3rem;margin-top:1.4rem;padding:0 0 .3rem;}
h3:before{content:"";display:inline-block;width:14px;height:14px;border-radius:4px;background:var(--sec);border:2px solid var(--ink);margin-right:10px;vertical-align:-.05em;}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p{color:var(--muted);font-size:.8rem;line-height:1.55;}
/* ---------- Abas ---------- */
[role="tablist"]{gap:8px!important;border:0!important;background:transparent!important;padding:0 0 4px!important;flex-wrap:wrap;box-shadow:none!important;}
[data-testid="stTab"]{height:auto!important;cursor:pointer;padding:8px 18px!important;border:2px solid var(--ink)!important;border-radius:999px!important;background:#fff!important;margin:0!important;}
[data-testid="stTab"] p{font:700 .85rem var(--disp)!important;color:var(--ink)!important;}
[data-testid="stTab"][data-selected="true"]{background:var(--sec)!important;box-shadow:3px 3px 0 var(--ink);}
[data-testid="stTab"][data-selected="true"] p{color:var(--on)!important;}
[data-testid="stTab"]>div[data-rac]:not([data-testid]),[role="tablist"]>div[aria-hidden],[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none!important;}
[data-testid="stTabPanel"]{padding-top:1.2rem;}
/* ---------- Notas ---------- */
.scope{background:var(--soft);border:2px solid var(--ink);border-radius:14px;padding:10px 16px;margin:0 6px 20px 0;color:var(--ink);font-size:.84rem;line-height:1.5;}
.scope:before{content:"ESCOPO";display:inline-block;background:var(--ink);color:#fff;font:700 .62rem var(--disp);letter-spacing:.14em;padding:3px 9px;border-radius:999px;margin-right:12px;vertical-align:.08em;}
.insight{background:#fff;border:2px solid var(--ink);border-radius:18px;box-shadow:5px 5px 0 var(--sec);padding:16px 22px;margin:12px 6px 20px 0;color:var(--ink);font-size:.95rem;line-height:1.55;}
.insight br{display:none;}
.insight b{display:table;background:var(--sec);color:var(--on);font:700 .66rem var(--disp);letter-spacing:.12em;text-transform:uppercase;padding:3px 10px;border-radius:999px;margin-bottom:8px;}
/* ---------- Controles ---------- */
.stButton button,.stDownloadButton button{border:2px solid var(--ink);border-radius:12px;background:#fff;color:var(--ink);font:700 .82rem var(--disp);box-shadow:3px 3px 0 var(--ink);padding:.4rem 1rem;transition:all .1s ease;}
.stButton button:hover,.stDownloadButton button:hover{background:var(--sec);color:var(--on);border-color:var(--ink);transform:translate(-1px,-1px);box-shadow:4px 4px 0 var(--ink);}
.stButton button:hover p,.stDownloadButton button:hover p{color:var(--on);}
[data-baseweb="select"]>div,[data-baseweb="input"]>div{background:#fff;border:2px solid var(--ink);border-radius:12px;}
[data-testid="stMultiSelect"] [data-tag]{background:var(--soft)!important;color:var(--ink)!important;border:1.5px solid var(--ink);border-radius:8px!important;}
[data-testid="stMultiSelect"] [data-tag] *{color:var(--ink)!important;}
.stMain [data-testid="stSelectbox"]{max-width:520px;}
[data-testid="stAlert"]{border:2px solid var(--ink);border-radius:14px;}
hr{border:0;border-top:2px dashed #CFC9BA;}
.footer{margin-top:2.5rem;padding:14px 20px;border:2px solid var(--ink);border-radius:14px;background:#fff;color:var(--muted);font-size:.76rem;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-right:6px;}
.footer b{color:var(--ink);font-family:var(--disp);}
.smallnote{color:var(--muted);font-size:.8rem;}
</style>'''
st.markdown(CSS,unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def load_base():return base()
@st.cache_data(show_spinner=False)
def load_table(name):return table(name)
@st.cache_data(show_spinner=False)
def calc_correlations(df):return correlations(df)
@st.cache_data(show_spinner=False)
def calc_cohort(df,years):return cohort(df,years)

def hero(kicker,title,description):
    num,_,name=kicker.partition(' · ')
    if not name:num,name='',kicker
    st.markdown(f'<div class="hero"><div class="hnum">{num}</div><div class="eyebrow">{name}</div><h1>{title}</h1><p>{description}</p></div>',unsafe_allow_html=True)

def scope(text):st.markdown(f'<div class="scope">{text}</div>',unsafe_allow_html=True)
def insight(title,text):st.markdown(f'<div class="insight"><b>{title}</b><br>{text}</div>',unsafe_allow_html=True)
def sub(title,desc=None):
    st.subheader(title)
    if desc:st.caption(desc)

def metrics(items):
    cs=st.columns(len(items))
    for c,item in zip(cs,items):
        title,value,*rest=item
        c.metric(title,value,delta=rest[0] if rest else None)

def fig_style(f,title=None,height=360):
    f.update_layout(template='plotly_white',font=dict(family=SANS,size=12,color='#38425A'),
        paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',colorway=PAL,margin=dict(l=26,r=28,t=66 if title else 28,b=26),
        title=dict(text=('<b>'+title+'</b>') if title else '',font=dict(family=SERIF,size=16,color=INK),xref='container',x=0,xanchor='left',yref='container',y=1,yanchor='top',pad=dict(l=24,t=18)),height=height,
        legend=dict(orientation='h',yanchor='bottom',y=1.0,xanchor='right',x=1,title_text='',font=dict(size=11,color='#38425A')),
        hoverlabel=dict(bgcolor='white',font=dict(family=SANS,size=12,color=INK),bordercolor=INK),separators=',.',bargap=.3)
    f.update_xaxes(showgrid=False,automargin=True,zeroline=False,showline=True,linecolor=INK,linewidth=1.5,ticks='outside',tickcolor=INK,ticklen=4,title_font=dict(size=11,color='#6B7488'))
    f.update_yaxes(gridcolor='#ECE8DD',gridwidth=1,automargin=True,zerolinecolor=INK,showline=False,title_font=dict(size=11,color='#6B7488'))
    f.update_traces(selector=dict(type='bar'),marker_line_width=1.5,marker_line_color=INK)
    f.update_traces(selector=dict(type='scatter',mode='lines+markers'),line=dict(width=3),marker=dict(size=9,line=dict(width=2,color='white')))
    return f

def chart(f,title=None,height=360,key=None):
    st.plotly_chart(fig_style(f,title,height),use_container_width=True,key=key,config={'displaylogo':False,'responsive':True,'toImageButtonOptions':{'format':'png','scale':2}})

def show_table(d, key, caption=None):
    if caption:st.caption(caption)
    st.dataframe(d,hide_index=True,use_container_width=True,height=min(420,70+35*len(d)))
    st.download_button('Baixar tabela CSV',d.to_csv(index=False,sep=';',decimal=',').encode('utf-8-sig'),file_name=f'{key}.csv',mime='text/csv',key=f'dl_{key}')

def bar(d,x,y,title,color=None,h=360,orientation=None,key=None,**kwargs):
    opts=dict(data_frame=d,x=x,y=y,color=color,orientation=orientation,color_discrete_sequence=PAL,**kwargs)
    f=px.bar(**opts)
    chart(f,title,h,key)

def heat(z,x,y,title,fmt='.2f',scale='Teal',height=390,key=None):
    z=np.asarray(z,dtype=float);div=scale=='RdBu'
    # Coordenadas inteiras fixas: anos e categorias são apenas rótulos.
    # Evita a inferência de eixos numéricos/data e o desalinhamento das anotações.
    xl=[str(v) for v in x];yl=[str(v) for v in y]
    if not xl or not yl or not np.isfinite(z).any():
        st.info('Não há valores disponíveis para este recorte.');return
    xi=list(range(len(xl)));yi=list(range(len(yl)))
    fin=z[np.isfinite(z)];lo,hi=fin.min(),fin.max()
    kw=dict(zmid=0,zmin=-max(abs(lo),abs(hi)),zmax=max(abs(lo),abs(hi))) if div else {}
    labels=[[[yy,xx] for xx in xl] for yy in yl]
    f=go.Figure(go.Heatmap(z=z,x=xi,y=yi,customdata=labels,colorscale=DIV if div else [[0,'#FFFFFF'],[1,TEAL]],xgap=3,ygap=3,colorbar=dict(thickness=10,outlinewidth=1.5,outlinecolor=INK,tickfont=dict(size=10)),hovertemplate='%{customdata[0]} · %{customdata[1]}<br>Valor: %{z:'+fmt+'}<extra></extra>',**kw))
    span=(max(abs(lo),abs(hi)) or 1) if div else ((hi-lo) or 1)
    for i in yi:
        for j in xi:
            if np.isfinite(z[i,j]):
                t=abs(z[i,j])/span if div else (z[i,j]-lo)/span
                f.add_annotation(x=j,y=i,xref='x',yref='y',text=br(z[i,j],0 if fmt=='.0f' else 2),showarrow=False,font=dict(size=10,color=(ON if not div else '#FFFFFF') if t>.6 else INK))
    f.update_xaxes(type='linear',tickmode='array',tickvals=xi,ticktext=xl,range=[-.5,len(xl)-.5],autorange=False,showgrid=False)
    f.update_yaxes(type='linear',tickmode='array',tickvals=yi,ticktext=yl,range=[len(yl)-.5,-.5],autorange=False,showgrid=False)
    chart(f,title,height,key)

def interval_plot(d,group,value,title,key=None,zero=False):
    if d.empty:st.info('Não há resultados para o recorte selecionado.');return
    f=go.Figure(go.Scatter(x=d[value],y=d[group],mode='markers',marker=dict(size=10,color=TEAL),
       error_x=dict(type='data',symmetric=False,array=(d['IC 95% superior']-d[value]).clip(lower=0),arrayminus=(d[value]-d['IC 95% inferior']).clip(lower=0),color=BLUE,thickness=2),
       customdata=d[['IC 95% inferior','IC 95% superior']],hovertemplate='%{y}<br>Estimativa %{x:.4f}<br>IC 95% [%{customdata[0]:.4f}; %{customdata[1]:.4f}]<extra></extra>'))
    if zero:f.add_vline(x=0,line_dash='dash',line_color=GRAY)
    chart(f,title,max(280,len(d)*60+100),key)

def risk_bar(d,by='Ano',key=None):
    q=d.groupby([by,'Risco'],observed=True).size().reset_index(name='Registros')
    q['Percentual (%)']=q.Registros/q.groupby(by).Registros.transform('sum')*100
    f=px.bar(q,x=by,y='Percentual (%)',color='Risco',color_discrete_map=RC,category_orders={'Risco':RISKS},hover_data=['Registros'])
    f.update_yaxes(range=[0,100],ticksuffix='%')
    chart(f,'Distribuição dos níveis de risco observados',340,key)

def descriptive_scope(d,years):
    scope(f'<b>Recorte descritivo:</b> {", ".join(map(str,years))} · {br(len(d),0)} registros escola-ano válidos · {br(d["Código Inep"].nunique(),0)} escolas distintas. Cada escola-ano tem o mesmo peso. Não é a taxa oficial agregada de estudantes.')

def filters(full):
    ss=st.session_state
    active=sum(bool(ss.get(k)) for k in ['regions','ufs','nets','locs','municipalities'])
    label='Filtros da base · '+(f'{active} filtro(s) ativo(s)' if active else 'todos os registros')
    with st.expander(label):
        c1,c2=st.columns([1,1.4])
        with c1:period=st.radio('Perspectiva temporal',['Longitudinal retrospectiva','Exploratória de desenvolvimento'],index=0,key='period')
        pool=[2022,2023] if period.startswith('Exploratória') else [2022,2023,2024,2025]
        with c2:years=st.multiselect('Ano de referência',pool,default=pool,key='years_dev' if len(pool)==2 else 'years_long')
        ys=sorted(years)
        d=full[full.Ano.isin(ys)]
        cols=st.columns(5)
        with cols[0]:
            regs=st.multiselect('Região',sorted(d.Região.dropna().unique()),key='regions',placeholder='Todos')
        if regs:d=d[d.Região.isin(regs)]
        with cols[1]:
            ufs=st.multiselect('Unidade federativa',sorted(d.UF.dropna().unique()),key='ufs',placeholder='Todos')
        if ufs:d=d[d.UF.isin(ufs)]
        with cols[2]:
            nets=st.multiselect('Rede de ensino',sorted(d.Rede.dropna().unique()),key='nets',placeholder='Todos')
        if nets:d=d[d.Rede.isin(nets)]
        with cols[3]:
            locs=st.multiselect('Localização',sorted(d.Localização.dropna().unique()),key='locs',placeholder='Todos')
        if locs:d=d[d.Localização.isin(locs)]
        with cols[4]:
            mun_labels=d.Município.fillna('Sem informação')+' / '+d.UF.fillna('Sem informação')
            mun=st.multiselect('Município / UF',sorted(mun_labels.unique()),key='municipalities',placeholder='Todos',help='O município é identificado junto à UF para evitar homônimos.')
        if mun:d=d[mun_labels.isin(mun)]
        def reset():
            for k in ['regions','ufs','nets','locs','municipalities','years_dev','years_long','period']:
                st.session_state.pop(k,None)
        b1,b2=st.columns([1,4])
        with b1:st.button('Limpar filtros',use_container_width=True,on_click=reset,key='reset')
        with b2:st.caption('Seleção vazia em região, UF, rede, localização ou município = todos. A análise usa somente taxas válidas.')
    return d.copy(),ys

def overview(d,years):
    hero('01 · Panorama geral','Abandono escolar em números','Ensino Médio regular • 2022–2025 • análise de escolas brasileiras')
    descriptive_scope(d,years)
    annual=summary(d,'Ano');last=d[d.Ano==max(years)];first=d[d.Ano==min(years)]
    delta=(last.Abandono.mean()-first.Abandono.mean()) if len(years)>1 and len(first) and len(last) else np.nan
    metrics([('Registros escola-ano',br(len(d),0)),('Escolas distintas com taxa válida',br(d['Código Inep'].nunique(),0)),('Média das taxas escolares de abandono',pct(d.Abandono.mean())),('Taxas iguais a zero',pct(d.Abandono.eq(0).mean()*100)),('Alto risco observado',pct(d.Abandono.gt(6.5).mean()*100))])
    if pd.notna(delta):
        trend='redução' if delta<0 else ('aumento' if delta>0 else 'estabilidade')
        insight('Evolução no recorte',f'Entre {min(years)} e {max(years)}, houve {trend} de {br(abs(delta))} p.p. na média das taxas escolares de abandono ({pct(first.Abandono.mean())} → {pct(last.Abandono.mean())}). A composição das escolas pode variar; consulte o painel de persistência para a coorte fixa.')
    a,b=st.columns([1.2,1])
    with a:
        q=annual.melt(id_vars=['Ano','Registros'],value_vars=[MEDIA,'Mediana'],var_name='Indicador',value_name='Taxa (%)')
        f=px.line(q,x='Ano',y='Taxa (%)',color='Indicador',markers=True,hover_data=['Registros'],color_discrete_sequence=[TEAL,BLUE]);f.update_xaxes(dtick=1);f.update_yaxes(rangemode='tozero',ticksuffix='%')
        chart(f,'Evolução anual das taxas escolares de abandono',365,'pan_anual')
    with b:risk_bar(d,key='pan_risco')
    a,b=st.columns(2)
    with a:
        show=st.radio('Distribuição',['Todas as taxas','Somente taxas positivas'],horizontal=True,key='dist')
        sample=d.Abandono if show.startswith('Todas') else d.loc[d.Abandono.gt(0),'Abandono']
        if len(sample):
            edges=np.linspace(0,100,101);h,e=np.histogram(sample,bins=edges);f=go.Figure(go.Bar(x=(e[:-1]+e[1:])/2,y=h,marker_color=TEAL,customdata=np.stack([e[:-1],e[1:]],axis=1),hovertemplate='Faixa %{customdata[0]:.0f}–%{customdata[1]:.0f}%<br>Registros: %{y}<extra></extra>'));f.update_xaxes(title='Taxa de abandono (%)');f.update_yaxes(title='Registros',type='log' if st.checkbox('Escala logarítmica de frequência',key='histlog') else 'linear');chart(f,'Distribuição da variável resposta',350,'pan_hist')
        else:st.info('Não há taxas positivas no recorte.')
    with b:
        q=annual.melt(id_vars=['Ano'],value_vars=['Abandono zero (%)','Alto risco (%)'],var_name='Indicador',value_name='Percentual (%)');f=px.bar(q,x='Ano',y='Percentual (%)',color='Indicador',barmode='group',color_discrete_sequence=[TEAL,RED]);f.update_yaxes(ticksuffix='%');chart(f,'Zeros e alto risco por ano',400,'pan_zeros')
    sub('Distribuição e heterogeneidade')
    a,b=st.columns(2)
    with a:
        q=summary(d,'Rede').sort_values(MEDIA);bar(q,MEDIA,'Rede','Abandono por dependência administrativa',h=335,orientation='h',key='pan_rede',hover_data=['Registros','Mediana','Abandono zero (%)'])
    with b:
        q=summary(d,'Localização');bar(q,'Localização',MEDIA,'Abandono por localização',h=335,key='pan_local',hover_data=['Registros','Mediana'])
    st.caption('Cortes experimentais de risco: baixo ≤ 0,6%; médio > 0,6% e ≤ 6,5%; alto > 6,5%. Não constituem classificação oficial do Inep.')
    with st.expander('Estatísticas e dados anuais'):
        show_table(annual,'pan_anual');st.write({'Assimetria':br(d.Abandono.skew(),4),'Excesso de curtose':br(d.Abandono.kurt(),4),'Percentil 80':pct(d.Abandono.quantile(.8)),'Percentil 95':pct(d.Abandono.quantile(.95)),'Percentil 99':pct(d.Abandono.quantile(.99))})

def territorial(d,years):
    hero('02 · Análise territorial','Desigualdades educacionais','Comparação das trajetórias regionais, UFs, municípios e redes de ensino.')
    descriptive_scope(d,years)
    q=summary(d,['Ano','Região']);f=px.line(q,x='Ano',y=MEDIA,color='Região',markers=True,color_discrete_map=REGION_COLORS,hover_data=['Registros','Mediana']);f.update_xaxes(dtick=1);f.update_yaxes(ticksuffix='%');chart(f,'Evolução por região',410,'territ_regioes')
    a,b=st.columns([1,1])
    with a:
        year=st.selectbox('Ano para comparação territorial',years,index=len(years)-1,key='territ_year');s=d[d.Ano==year]
        if s.empty:st.info('Não existem observações nesse ano para o recorte.');return
        m=summary(s,'UF');order=st.radio('Ordenação',['Maiores médias','Menores médias'],horizontal=True,key='uf_order');n=st.slider('Quantidade de UFs',1,max(1,len(m)),min(12,len(m)),key='uf_n') if len(m)>1 else 1
        m=m.sort_values(MEDIA,ascending=order=='Menores médias').head(n).iloc[::-1];bar(m,MEDIA,'UF',f'Média das taxas escolares de abandono por UF · {year}',orientation='h',h=max(380,n*24+100),key='territ_rank',hover_data=['Registros','Alto risco (%)'])
    with b:
        q=summary(s,['Região','Localização']);f=px.bar(q,x='Região',y=MEDIA,color='Localização',barmode='group',hover_data=['Registros'],color_discrete_sequence=[TEAL,GOLD]);chart(f,f'Contrastes urbano–rurais · {year}',420,'territ_rural')
    p=summary(d,['UF','Ano']).pivot(index='UF',columns='Ano',values=MEDIA).reindex(columns=years)
    if len(p):
        sub('Mapa de calor das unidades federativas','Cores representam médias das taxas escolares de abandono; células vazias indicam ausência de observações no recorte.')
        heat(p.to_numpy(),p.columns.astype(str),p.index,'Evolução da média das taxas escolares de abandono por UF (%)',height=max(410,len(p)*23+100),key='territ_heat')
    if len(years)>1:
        p=p.dropna(subset=[years[0],years[-1]]).copy();p['Variação (p.p.)']=p[years[-1]]-p[years[0]];p['Redução relativa (%)']=100*(1-p[years[-1]]/p[years[0]].replace(0,np.nan));p=p.reset_index().sort_values('Variação (p.p.)')
        if not p.empty:
            f=px.bar(p,x='Variação (p.p.)',y='UF',orientation='h',color=p['Variação (p.p.)'].gt(0).map({True:'Aumento',False:'Redução ou estabilidade'}),color_discrete_map={'Aumento':RED,'Redução ou estabilidade':TEAL});chart(f,f'Variação absoluta entre {years[0]} e {years[-1]}',max(390,len(p)*22+100),'territ_change')
            show_table(p,'territ_variacao','Redução relativa indefinida quando a média inicial é zero.')
    sub('Municípios e redes')
    minobs=st.number_input('Mínimo de escolas no ano selecionado',min_value=1,max_value=1000,value=10,step=1,key='min_mun')
    q=summary(s,['UF','Município']);q=q[q.Registros>=minobs].sort_values(MEDIA,ascending=False)
    show_table(q.head(100),'municipios','Até 100 municípios com maior média e suporte mínimo selecionado. Não é um ranking de qualidade; diferenças de composição e pequenas amostras exigem cautela.')
    show_table(summary(s,['Região','Rede']),'territ_rede')

def factors(d,years):
    hero('03 · Fatores associados','Condições escolares e contexto socioeconômico','Infraestrutura, INSE, distorção idade-série, acessibilidade e condições de ensino.')
    descriptive_scope(d,years)
    t1,t2,t3,t4=st.tabs(['Associações','Infraestrutura','INSE','Condições de ensino'])
    with t1:
        c=calc_correlations(d[['Abandono']+FACTORS]);top=st.slider('Quantidade de indicadores',5,max(5,len(FACTORS)),min(15,len(FACTORS)),key='cor_top')
        if not c.empty:
            m=c.head(top).iloc[::-1].melt(id_vars=['Atributo','Registros válidos'],value_vars=['Pearson','Spearman'],var_name='Método',value_name='Correlação')
            f=px.bar(m,x='Correlação',y='Atributo',color='Método',barmode='group',orientation='h',hover_data=['Registros válidos'],color_discrete_sequence=[BLUE,TEAL]);f.add_vline(x=0,line_color=GRAY);chart(f,'Associações marginais com a taxa de abandono',max(440,top*28+100),'factors_corr');show_table(c,'factors_corr')
        st.caption('Pearson: associação linear. Spearman: associação monotônica. Pares válidos; nenhuma correlação é estimativa causal.')
        if len(d)>1:
            selected=st.multiselect('Indicadores para matriz de correlação',FACTORS,default=['Abandono anterior','Distorção idade-série','TDI anterior','INSE escolar','INSE municipal','Matrículas','Pedagógica'],key='corr_cols')
            if selected:
                corr=d[['Abandono']+selected].corr(method='spearman');heat(corr.values,corr.columns,corr.index,'Matriz de Spearman',scale='RdBu',height=max(430,len(corr)*35+130),key='corr_matrix')
    with t2:
        inds=['Básica','Física','Tecnológica','Pedagógica','Acessibilidade'];ind=st.selectbox('Indicador de infraestrutura',inds,key='infra_ind');q=bins_summary(d,ind,method='valores' if ind=='Básica' else 'quantis');bar(q,'Faixa',MEDIA,'Abandono por faixa do indicador',key='infra_faixa',hover_data=['Registros','Valor médio']);show_table(q,'infra_faixas')
        q=d.groupby('Rede',observed=True)[inds].mean().reset_index().melt(id_vars='Rede',var_name='Índice',value_name='Disponibilidade média (%)');bar(q,'Rede','Disponibilidade média (%)','Disponibilidade dos recursos por rede',color='Índice',barmode='group',key='infra_rede',h=410)
        insight('Definição dos índices','Infraestrutura básica = quatro componentes (água potável, energia da rede pública, esgotamento por rede ou fossa e coleta de lixo). Os índices físico, tecnológico e pedagógico sintetizam os recursos selecionados no notebook. Todos têm pesos iguais por componente. Acessibilidade é o percentual dos nove recursos registrados. As relações não demonstram efeitos causais.')
    with t3:
        year=st.selectbox('Ano de análise socioeconômica',years,index=len(years)-1,key='inse_year');s=d[d.Ano.eq(year)&d.Rede.ne('Privada')];st.caption('Escolas públicas com taxa válida; comparação por ano, sem misturar referências do Saeb. Quartis empíricos recalculados no recorte; não são níveis oficiais do INSE.')
        if s.empty:st.info('O recorte não inclui escolas públicas com taxas válidas no ano selecionado.')
        else:
            metrics([('Escolas públicas',br(len(s),0)),('INSE escolar disponível',pct(s['INSE escolar'].notna().mean()*100)),('INSE municipal disponível',pct(s['INSE municipal'].notna().mean()*100)),('Referência do INSE',', '.join(map(str,sorted(s['Referência INSE'].dropna().astype(int).unique()))))])
            a,b=st.columns(2)
            for cont,ind in [(a,'INSE escolar'),(b,'INSE municipal')]:
                with cont:
                    q=bins_summary(s,ind,n=4)
                    if q.empty:st.info(f'{ind} indisponível no recorte.');continue
                    q['Quartil empírico']=[f'Q{i+1}' for i in range(len(q))];bar(q,'Quartil empírico',MEDIA,f'{ind} e abandono',key='inse_'+ind,hover_data=['Faixa','Registros','Valor médio']);show_table(q,'inse_'+ind)
            insight('O que o INSE representa','Indicador de Nível Socioeconômico (Inep), baseado nos questionários do Saeb sobre escolaridade familiar, bens e serviços domiciliares. Caracteriza as condições socioeconômicas dos estudantes; não mede renda monetária diretamente. O INSE municipal utilizado representa a rede pública do município.')
    with t4:
        v=st.selectbox('Indicador educacional',['Distorção idade-série','Abandono anterior','TDI anterior','IED médio','IED elevado','Horas-aula','Alunos por turma','Matrículas','Salas climatizadas','Salas acessíveis','Crescimento log'],key='educ_factor');q=bins_summary(d,v,5);bar(q,'Faixa',MEDIA,'Média das taxas escolares de abandono por faixa',key='educ_bars',hover_data=['Registros','Valor médio']);show_table(q,'educ_faixas')
        q=d[[v,'Abandono','Rede']].dropna()
        if len(q):
            q=q.sample(min(3500,len(q)),random_state=42);f=px.scatter(q,x=v,y='Abandono',color='Rede',opacity=.45,render_mode='webgl',color_discrete_sequence=PAL,labels={'Abandono':'Taxa de abandono (%)'});chart(f,'Relação entre indicador e taxa escolar de abandono (amostra visual)',415,'educ_scatter')
        st.caption('Amostra determinística de até 3.500 pontos apenas no gráfico de dispersão; médias e faixas usam todos os registros válidos do recorte.')

def persistence(d,years):
    hero('04 · Persistência','Trajetórias das mesmas escolas','Coorte fixa, mudanças de situação e transições observadas entre anos consecutivos.')
    descriptive_scope(d,years)
    if len(years)<2:st.info('Selecione pelo menos dois anos para analisar a trajetória de uma coorte.');return
    w,h,c=calc_cohort(d[['Código Inep','Ano','Abandono']],tuple(years))
    if w.empty:st.info('Não existem escolas com taxa válida em todos os anos e filtros selecionados.');return
    n=len(w);persistent=int(c.loc[c['Anos em alto risco']==len(years),'Escolas'].iloc[0]);reduction=int(h.loc[h.Situação.eq('Redução'),'Escolas'].iloc[0]);increase=int(h.loc[h.Situação.eq('Aumento'),'Escolas'].iloc[0]);metrics([('Escolas no painel fixo',br(n,0)),('Reduziram a taxa',pct(100*reduction/n)),('Aumentaram a taxa',pct(100*increase/n)),('Alto risco em todos os anos',br(persistent,0))])
    a,b=st.columns(2)
    with a:
        q=pd.DataFrame({'Ano':w.columns,MEDIA:w.mean().values});f=px.line(q,x='Ano',y=MEDIA,markers=True);f.update_xaxes(dtick=1);f.update_yaxes(ticksuffix='%');chart(f,'Evolução média da coorte fixa',340,'pers_evol')
    with b:
        h['Percentual (%)']=100*h.Escolas/n;f=px.pie(h,names='Situação',values='Escolas',hole=.62,color='Situação',color_discrete_map={'Redução':TEAL,'Sem alteração':GRAY,'Aumento':RED});f.update_traces(textinfo='percent');chart(f,f'Mudança entre {years[0]} e {years[-1]}',340,'pers_donut')
    a,b=st.columns(2)
    with a:bar(c,'Anos em alto risco','Escolas','Persistência acima do corte de 6,5%',key='pers_cont')
    with b:
        yr=st.selectbox('Ano atual da transição',years,index=len(years)-1,key='pers_transition_year');p=d[d.Ano.eq(yr)];mat=risk_transition(p);heat(mat.values,mat.columns,mat.index,f'{yr-1} → {yr}: linhas anteriores, colunas atuais',fmt='.0f',height=325,key='pers_heat')
    st.caption('A coorte exige presença em todos os anos selecionados sob os filtros vigentes. As transições usam a taxa anterior original da mesma escola (ano imediatamente anterior), quando disponível; os filtros referem-se ao registro atual.')
    show_table(c,'pers_cont')
    with st.expander('Escolas com alto risco persistente (consulta retrospectiva)'):
        ids=w.index[w.gt(6.5).all(axis=1)];meta=d[d.Ano.eq(years[-1])].set_index('Código Inep')[['Escola','UF','Município','Rede']];q=meta.join(w.loc[ids],how='inner').reset_index();q.columns=[str(i) for i in q.columns];show_table(q,'pers_escolas','Não constitui avaliação causal, previsão futura ou indicação automática de intervenção.')

def model_scope():scope('<b>Resultados experimentais preservados.</b> Treinamento inicial: 2022–2023 (A–D); modelos finais E: 2023, com atributos históricos de 2022. Validação: 2024; teste final: 2025. Os filtros descritivos não se aplicam às métricas agregadas dos modelos.')

def modeling():
    hero('05 · Modelagem preditiva','Estimação da taxa de abandono','Comparação de configurações, regressão em duas etapas, otimização e generalização temporal.')
    model_scope();t1,t2,t3,t4=st.tabs(['Resultados finais','Configurações e ablação','Regressão Two-part','Otimização'])
    with t1:
        d=load_table('reg_final');period=st.selectbox('Conjunto de avaliação',['Teste - 2025','Validação - 2024'],key='reg_period');q=d[d.Conjunto.eq(period)];model=st.selectbox('Modelo em destaque',q.Modelo.tolist(),key='reg_model');r=q[q.Modelo.eq(model)].iloc[0];metrics([('MAE (p.p.)',br(r.MAE,4)),('RMSE (p.p.)',br(r.RMSE,4)),('R²',br(r['R²'],4)),('MAE em alto risco (p.p.)',br(r['MAE alto risco'],4))])
        metric=st.radio('Métrica de comparação',['RMSE','MAE','R²','MAE alto risco'],horizontal=True,key='reg_metric');f=px.bar(d,x='Modelo',y=metric,color='Conjunto',barmode='group',color_discrete_sequence=[BLUE,TEAL]);chart(f,'Comparação entre validação e teste',400,'reg_final')
        sub('Baselines no teste de 2025','A comparação com persistência histórica considera somente as 28.875 escolas com histórico válido.')
        a,b=st.columns(2)
        with a:
            bas=load_table('reg_baselines');bas['Método']=bas.Modelo+' · '+bas.Configuração.astype(str);v=metric if metric in bas else 'RMSE';bar(bas.sort_values(v,ascending=False),v,'Método','Baselines nacionais',orientation='h',h=410,key='reg_base',hover_data=['Registros'])
        with b:
            p=load_table('reg_persistencia');bar(p.sort_values(v,ascending=False),v,'Modelo','Comparação no subconjunto com histórico',orientation='h',h=410,key='reg_persist',hover_data=['Registros'])
        f=load_table('reg_faixas');f['Risco real']=f.RISCO_ABANDONO.map({0:'Baixo',1:'Médio',2:'Alto'});g=f.melt(id_vars=['Risco real','Registros'],value_vars=['Abandono_real_medio','Abandono_previsto_medio'],var_name='Indicador',value_name='Taxa (%)');g.Indicador=g.Indicador.map({'Abandono_real_medio':'Média das taxas escolares de abandono observadas','Abandono_previsto_medio':'Média das taxas escolares de abandono estimadas'});bar(g,'Risco real','Taxa (%)','Taxas observadas e estimadas por risco real · XGBoost, 2025',color='Indicador',barmode='group',key='reg_realpred',hover_data=['Registros'])
        insight('Limitação relevante','No grupo de alto risco, a média observada foi 11,90% e a estimada 6,19%. O modelo suaviza extremos; por isso, a regressão não deve substituir a classificação de risco nem o acompanhamento contextual das escolas.')
        show_table(q,'reg_final_'+period);show_table(f,'reg_faixas')
    with t2:
        d=load_table('reg_direta');v=st.radio('Métrica da regressão direta',['RMSE','MAE','R²'],horizontal=True,key='direct_metric');mat=d.pivot(index='Modelo',columns='Configuração',values=v).reindex(columns=CONFIGS);heat(mat.values,mat.columns,mat.index,f'{v} na validação de 2024',height=350,key='reg_directheat',scale='Teal')
        comp=load_table('reg_ablacao');a=st.selectbox('Comparação de atributos e janelas',comp.Comparação.unique(),index=len(comp.Comparação.unique())-1,key='ablation');q=comp[comp.Comparação.eq(a)];bar(q,'Modelo','Redução RMSE (%)','Ganho de RMSE relativo ao experimento anterior',key='reg_ablation',hover_data=['RMSE anterior','RMSE posterior','Objetivo'])
        st.caption('D → D_2023: mesma seleção de 39 atributos, alteração da janela de treinamento. D_2023 → E: mesmos dados de 2023, acréscimo dos três atributos históricos. E utiliza 42 atributos. Importância SHAP não mede perda de desempenho por remoção.')
        configs=pd.DataFrame({'Configuração':CONFIGS,'Preditores':[66,70,72,39,39,42],'Treinamento':['2022–2023']*4+['2023','2023'],'Histórico como preditor':['Não']*5+['Sim']});st.dataframe(configs,hide_index=True,use_container_width=True)
        show_table(d,'reg_direta')
    with t3:
        st.markdown('A estimação combina a ocorrência de abandono com sua magnitude positiva, em vez de ajustar diretamente uma única regressão em uma distribuição com muitos zeros.')
        st.latex(r'\widehat{E}(Y\mid X)=\widehat{P}(Y>0\mid X)\,\widehat{E}(Y\mid Y>0,X)')
        d=load_table('reg_comparacao_two_part');v=st.radio('Métrica da comparação pareada',['RMSE','MAE','MAE alto risco','MAE abandono zero'],horizontal=True,key='two_metric');d['Experimento']=d.Algoritmo+' · '+d.Configuração;cols=[v+' original',v+' Two-part'];m=d.melt(id_vars='Experimento',value_vars=cols,var_name='Método',value_name='Erro (p.p.)');bar(m,'Erro (p.p.)','Experimento','Regressão direta e Two-part na validação',color='Método',orientation='h',barmode='group',h=480,key='two_compare');show_table(d,'two_part')
        show_table(load_table('reg_componentes_validacao'),'two_componentes','Desempenho das etapas de ocorrência e magnitude.')
    with t4:
        d=load_table('reg_optuna');algo=st.multiselect('Algoritmos',d.Algoritmo.unique(),default=list(d.Algoritmo.unique()),key='opt_alg');q=d[d.Algoritmo.isin(algo)].sort_values(['Algoritmo','number']);q['Melhor RMSE acumulado']=q.groupby('Algoritmo').value.cummin()
        if not q.empty:
            f=px.scatter(q,x='number',y='value',color='Algoritmo',labels={'number':'Tentativa','value':'RMSE de validação'},color_discrete_sequence=PAL,hover_data=['user_attrs_MAE','user_attrs_MAE alto risco']);chart(f,'65 tentativas de otimização',380,'reg_trials');f=px.line(q,x='number',y='Melhor RMSE acumulado',color='Algoritmo',markers=True,color_discrete_sequence=PAL);chart(f,'Melhor RMSE acumulado por algoritmo',350,'reg_best')
        show_table(load_table('reg_hiperparametros'),'reg_hyper')

def classification():
    hero('06 · Classificação','Priorização de escolas','Estratégias de alerta, desempenho no teste e decisões de triagem na validação.')
    model_scope();a,b,c=st.tabs(['Teste final','Limiar de decisão em 2024','Modelos de classificação'])
    with a:
        d=load_table('clf_final');model=st.selectbox('Estratégia avaliada no teste de 2025',d.Modelo.tolist(),key='clf_policy');r=d[d.Modelo.eq(model)].iloc[0];metrics([('F1 macro',br(r['F1 macro'],4)),('Recall de alto risco',pct(100*r['Recall alto risco'])),('Precisão de alto risco',pct(100*r['Precisão alto risco'])),('Alertas de alto risco',br(r['Alertas alto risco'],0))])
        mats={'Equilibrado - 0.40':'equilibrado','Prioritário - 0.25':'prioritario','Argmax':'argmax','Classificação indireta':'indireta'};m=load_table('confusao_'+mats[model]).set_index('Real');a1,b1=st.columns(2)
        with a1:
            normalized=st.checkbox('Normalizar pelas classes reais (%)',key='clf_norm');z=m.div(m.sum(axis=1),axis=0)*100 if normalized else m;heat(z.values,z.columns,z.index,'Matriz de confusão: real × previsto',fmt='.2f' if normalized else '.0f',height=380,key='clf_conf')
        with b1:
            q=load_table('clf_classes');q=q[q.Cenário.eq(model)].melt(id_vars=['Classe','Registros'],value_vars=['Precisão','Recall','F1-score'],var_name='Métrica',value_name='Valor');q['Valor (%)']=100*q.Valor;bar(q,'Classe','Valor (%)','Desempenho por classe',color='Métrica',barmode='group',key='clf_classes',hover_data=['Registros'])
        q=d.melt(id_vars='Modelo',value_vars=['Recall alto risco','Precisão alto risco','F1 macro'],var_name='Métrica',value_name='Valor');q['Valor (%)']=100*q.Valor;bar(q,'Modelo','Valor (%)','Comparação das quatro estratégias',color='Métrica',barmode='group',key='clf_all',h=405)
        hits=int(m.loc['Alto','Alto']);alerts=int(m.Alto.sum());miss=int(m.loc['Alto'].sum()-hits);metrics([('Alto risco identificado',br(hits,0)),('Falsos alertas de alto risco',br(alerts-hits,0)),('Alto risco não identificado',br(miss,0))]);insight('Compromisso operacional','O cenário prioritário identifica 478 escolas adicionais de alto risco em relação ao equilibrado, ao custo de 1.651 falsos alertas adicionais. Os escores ponderados de risco não são probabilidades calibradas; os alertas apoiam triagem, não decisões automáticas.')
        st.caption('No teste de 2025, o recall prioritário de 69,00% ficou abaixo da meta pontual de 70% (IC95%: 67,21%–70,82%).')
        show_table(d,'clf_final')
    with b:
        q=load_table('clf_regras');q=q[(q.Abordagem=='Otimizado')&(q.Modelo=='XGBoost')&(q.Configuração=='E')&(q.Regra=='Limiar')].sort_values('Limiar alto risco');levels=sorted(q['Limiar alto risco'].dropna().unique().tolist());threshold=st.select_slider('Limiar do escore de alto risco (experimentos efetivamente avaliados)',options=levels,value=.4,key='clf_thresh');r=q[np.isclose(q['Limiar alto risco'],threshold)].iloc[0];metrics([('Recall alto risco',pct(100*r['Recall alto risco'])),('Precisão alto risco',pct(100*r['Precisão alto risco'])),('F1 macro',br(r['F1 macro'],4)),('Alertas em 2024',br(r['Alertas alto risco'],0))]);m=q.melt(id_vars='Limiar alto risco',value_vars=['Recall alto risco','Precisão alto risco','F1 macro'],var_name='Métrica',value_name='Valor');f=px.line(m,x='Limiar alto risco',y='Valor',color='Métrica',markers=True);f.add_vline(x=threshold,line_color=NAVY,line_dash='dash');f.add_hline(y=.70,line_color=RED,line_dash='dot');chart(f,'Compromisso precisão–recall na validação',400,'clf_threshold');st.caption('A linha pontilhada representa a meta experimental de recall de 70%. A exploração é feita em 2024; o teste de 2025 permanece como avaliação independente das regras originalmente selecionadas.');show_table(q,'clf_regras_validacao')
    with c:
        q=load_table('clf_inicial');v=st.radio('Métrica dos classificadores iniciais',['F1 macro','Acurácia balanceada','Recall alto risco','Precisão alto risco','AUC macro'],horizontal=True,key='clf_init_m');p=q.pivot(index='Modelo',columns='Configuração',values=v).reindex(columns=CONFIGS);heat(p.values,p.columns,p.index,f'{v} na validação',height=360,key='clf_init');show_table(q,'clf_inicial');show_table(load_table('clf_hiperparametros'),'clf_hyper')

def shap_page():
    hero('07 · Inteligência artificial explicável','O que influencia as estimativas?','Contribuições SHAP globais, dimensões, dependência, segmentos e exemplos individuais.')
    model_scope();t1,t2,t3,t4=st.tabs(['Importância global','Dependência dos atributos','Segmentos e casos','Estabilidade e natureza temporal'])
    components=pd.concat([load_table('shap_taxa_final'),load_table('shap_componentes')],ignore_index=True)
    with t1:
        component=st.selectbox('Componente explicado',['Taxa final de abandono','Ocorrência','Magnitude','Risco alto','Risco médio','Risco baixo'],key='shap_comp');q=components[components.Componente.eq(component)].copy();q['Atributo']=q.Variável.map(label);top=st.slider('Atributos exibidos',5,42,15,key='shap_top');m=q.nlargest(top,'Importância relativa (%)').iloc[::-1];metrics([('Componente',component),('Atributos',br(len(q),0)),('Amostra explicada','300' if component=='Taxa final de abandono' else '5.000'),('Importância dos 2 primeiros',pct(q['Importância relativa (%)'].nlargest(2).sum()))]);bar(m,'Importância relativa (%)','Atributo','Importância relativa dos atributos (SHAP médio absoluto)',orientation='h',h=max(440,top*23+95),key='shap_topplot',hover_data=['Variável','Dimensão','SHAP médio absoluto'])
        if component=='Taxa final de abandono':
            dim=load_table('shap_dimensoes_final').rename(columns={'Importancia_relativa':'Importância relativa (%)'});st.caption('Explicação da saída completa Two-part via SHAP por permutação; unidade da saída: pontos percentuais da taxa estimada.')
        else:
            dim=load_table('shap_dimensoes_componentes');dim=dim[dim.Componente.eq(component)];st.caption('TreeSHAP dos componentes: ocorrência e risco em margem bruta; magnitude na saída do regressor. Não são contribuições causais nem variações diretas em probabilidade.')
        bar(dim.sort_values('Importância relativa (%)'),'Importância relativa (%)','Dimensão','Importância por dimensão temática',orientation='h',h=455,key='shap_dim');show_table(q,'shap_importancia')
    with t2:
        d=load_table('shap_dependencia');v=st.selectbox('Atributo explicado',d.Variável.unique(),format_func=label,key='shap_dep_v');q=d[d.Variável.eq(v)].sort_values('Valor médio');m=q.melt(id_vars=['Faixa','Valor médio','Registros'],value_vars=['SHAP médio ocorrência','SHAP médio magnitude','SHAP médio alto risco'],var_name='Componente',value_name='SHAP médio');f=px.line(m,x='Valor médio',y='SHAP médio',color='Componente',markers=True,hover_data=['Faixa','Registros']);f.add_hline(y=0,line_color=GRAY);chart(f,f'Dependência descritiva SHAP · {label(v)}',425,'shap_dep');show_table(q,'shap_dep')
        st.caption('As faixas são as calculadas sobre a amostra de explicação. Sinal positivo indica aumento da saída explicada, condicionalmente ao modelo; não demonstra efeito de intervenção.')
    with t3:
        d=load_table('shap_segmentos');comp=st.selectbox('Componente para segmentação',d.Componente.unique(),key='shap_seg_comp');dim=st.selectbox('Segmentação',d.Segmentação.unique(),format_func=lambda v:DIMENSIONS.get(v,v),key='shap_seg_dim');q=d[d.Componente.eq(comp)&d.Segmentação.eq(dim)];p=q.pivot(index='Dimensão temática',columns='Grupo',values='Importância relativa (%)');heat(p.values,p.columns,p.index,'Importância relativa por segmento (%)',height=510,key='shap_seg');show_table(q,'shap_segmentos','Verifique o número de registros e o indicador de amostra reduzida.')
        d=load_table('shap_casos');case=st.selectbox('Caso ilustrativo anonimizado',d.Caso.unique(),key='shap_case');q=d[d.Caso.eq(case)].copy();q['Atributo']=q.Variável.map(label);q=q.nlargest(12,'SHAP alto risco',keep='first') if False else q.loc[q['SHAP alto risco'].abs().nlargest(12).index];q=q.sort_values('SHAP alto risco');q['Contribuição']=np.where(q['SHAP alto risco']>=0,'Aumenta margem','Reduz margem');f=px.bar(q,x='SHAP alto risco',y='Atributo',color='Contribuição',orientation='h',color_discrete_map={'Aumenta margem':RED,'Reduz margem':TEAL},hover_data=['Valor observado','Dimensão']);f.add_vline(x=0,line_color=GRAY);chart(f,'Contribuições individuais para a margem de alto risco',460,'shap_casechart')
    with t4:
        d=load_table('shap_estabilidade');show_table(d,'shap_stability','Estabilidade numérica condicional das importâncias: 200 reamostragens das explicações já calculadas.')
        q=load_table('shap_natureza_temporal');bar(q,'Importancia_relativa','Componente','Importância por natureza temporal dos atributos (%)',color='Natureza',orientation='h',barmode='stack',key='shap_temporal',h=430);insight('Limite temporal','A maior parte da importância depende de atributos contemporâneos. O estudo demonstra generalização temporal entre anos, não uma capacidade comprovada de alerta antecipado antes da disponibilidade dos indicadores do ano corrente.')

def validation():
    hero('08 · Validação estatística','Robustez, calibração e limitações','Intervalos de confiança, diferenças pareadas, heterogeneidade e confiabilidade dos escores.')
    model_scope();t1,t2,t3,t4=st.tabs(['Bootstrap','Calibração','Desempenho por segmento','Auditoria temporal'])
    with t1:
        source=st.radio('Família de avaliação',['Regressão','Classificação','Persistência histórica','Discriminação'],horizontal=True,key='boot_family');names={'Regressão':'ic_reg','Classificação':'ic_clf','Persistência histórica':'ic_persistencia','Discriminação':'ic_discriminacao'};d=load_table(names[source]);v=st.selectbox('Métrica',d.Métrica.unique(),key='boot_metric_'+source);q=d[d.Métrica.eq(v)];interval_plot(q,'Modelo','Estimativa pontual',f'{v}: estimativa e intervalo de confiança de 95%',key='boot_interval');show_table(q,'boot_'+names[source]);st.caption('2.000 reamostragens por escola no teste, com percentis empíricos; incerteza condicional aos modelos treinados. Não abrange variabilidade de novo treinamento ou dependência geográfica.')
        pair=st.radio('Diferenças pareadas',['Regressão','Classificação','Persistência'],horizontal=True,key='boot_pair');pn={'Regressão':'ic_reg_pareado','Classificação':'ic_clf_pareado','Persistência':'ic_persistencia_pareado'};d=load_table(pn[pair]);v=st.selectbox('Métrica pareada',d.Métrica.unique(),key='boot_pair_metric_'+pair);q=d[d.Métrica.eq(v)];interval_plot(q,'Comparação','Diferença observada','Diferença entre métodos e IC 95%',key='boot_pair_plot',zero=True);show_table(q,'boot_pair_'+pn[pair]);st.caption('IC que contém zero não demonstra diferença estatística nessa comparação. Resultados exploratórios, sem ajuste por múltiplas comparações.')
    with t2:
        d=load_table('cal_metricas');comp=st.selectbox('Componente',['Ocorrência de abandono','Risco baixo','Risco médio','Risco alto'],key='cal_comp');q=d[d.Componente.eq(comp)];m=q[q.Conjunto.eq('Teste - 2025')].iloc[0];metrics([('ECE em 2025',pct(m.ECE*100)),('Brier score',br(m['Brier score'],4)),('AUC',br(m.AUC,4)),('Viés do escore (p.p.)',br(m['Viés probabilístico']*100))]);q2=load_table('cal_faixas');q2=q2[q2.Componente.eq(comp)];f=px.line(q2,x='Probabilidade_media',y='Frequencia_observada',color='Conjunto',markers=True,hover_data=['Faixa','Registros'],labels={'Probabilidade_media':'Escore médio previsto','Frequencia_observada':'Frequência observada'});f.add_trace(go.Scatter(x=[0,1],y=[0,1],mode='lines',line=dict(color=GRAY,dash='dash'),name='Calibração ideal'));f.update_xaxes(range=[0,1]);f.update_yaxes(range=[0,1]);chart(f,'Curva de calibração — 10 faixas uniformes',460,'cal_curve');m=q.melt(id_vars='Conjunto',value_vars=['Prevalência real','Probabilidade média'],var_name='Indicador',value_name='Proporção');m['Percentual (%)']=100*m.Proporção;bar(m,'Conjunto','Percentual (%)','Prevalência real versus escore médio',color='Indicador',barmode='group',key='cal_prev');show_table(q,'cal_metricas');st.caption('O classificador foi ponderado por classes. Seus escores podem estar descalibrados; não devem ser interpretados diretamente como probabilidades individuais de abandono ou alto risco.')
        q=load_table('cal_alertas');show_table(q,'cal_alertas','Calibração dos grupos com e sem alerta nas regras selecionadas.')
    with t3:
        fam=st.radio('Tipo de modelo',['Regressão','Classificação'],horizontal=True,key='seg_family');d=load_table('reg_segmentos' if fam=='Regressão' else 'clf_segmentos');dim=st.selectbox('Dimensão de comparação',d.Dimensão.unique(),format_func=lambda v:DIMENSIONS.get(v,v),key='seg_dim_'+fam);q=d[d.Dimensão.eq(dim)].copy()
        if fam=='Classificação':
            model=st.selectbox('Estratégia',q.Modelo.unique(),key='seg_clf_model');q=q[q.Modelo.eq(model)];v=st.radio('Métrica',['Recall alto risco','Precisão alto risco','F1 macro','Acurácia balanceada'],horizontal=True,key='seg_clf_metric');q['Métrica (%)']=q[v]*100;bar(q.sort_values('Métrica (%)'),'Métrica (%)','Grupo',v,orientation='h',h=390,key='seg_clf',hover_data=['Registros','Registros alto risco'])
        else:
            v=st.radio('Métrica',['RMSE','MAE','R²'],horizontal=True,key='seg_reg_metric');bar(q.sort_values(v),v,'Grupo',f'{v} por segmento no teste',orientation='h',h=390,key='seg_reg',hover_data=['Registros'])
        show_table(q,'seg_'+fam);st.caption('Segmentos com poucas escolas ou poucas ocorrências de alto risco apresentam maior instabilidade. O desempenho não é uniforme entre territórios e redes.')
    with t4:
        q=load_table('auditoria_preditores');n=q.Natureza.value_counts().rename_axis('Natureza').reset_index(name='Atributos');bar(n,'Natureza','Atributos','Natureza temporal dos 42 preditores',key='audit_temporal');show_table(load_table('auditoria_lags'),'audit_lags');show_table(q,'audit_preditores');show_table(load_table('auditoria_temporal'),'audit_conclusoes');insight('Conclusão metodológica','Os atributos históricos foram conferidos com o ano imediatamente anterior, sem uso de desfechos futuros. Os atributos históricos foram construídos antes da exclusão de registros com taxa de abandono ausente. A disponibilidade operacional dos indicadores contemporâneos antes do fechamento de cada ano não foi demonstrada. O dashboard não constitui um sistema validado de alerta precoce.')

@st.cache_data(show_spinner=False)
def parse_predictions(raw):
    # O notebook exporta CSV com ponto e vírgula e vírgula decimal.
    for sep,decimal in [(';',','),(',', '.')]:
        d=pd.read_csv(BytesIO(raw),sep=sep,decimal=decimal,dtype={'CO_ENTIDADE':str},encoding='utf-8-sig')
        if 'CO_ENTIDADE' in d.columns:return predictions_validate(d,load_base())
    raise ValueError('Formato CSV incompatível. Utilize Previsoes_2025.csv exportado pelo notebook.')

def school(d,years):
    hero('09 · Consulta escolar','Histórico por escola','Indicadores observados no Censo Escolar e consulta das estimativas já produzidas no teste de 2025.')
    descriptive_scope(d,years)
    query=st.text_input('Pesquise pelo nome da escola ou código Inep',key='school_query',placeholder='Digite pelo menos três caracteres')
    if len(query.strip())<3:st.info('Digite pelo menos três caracteres e, se necessário, use os filtros de UF e município.');return
    q=d[['Código Inep','Escola','UF','Município']].drop_duplicates('Código Inep',keep='last');mask=q.Escola.fillna('').str.contains(query.strip(),case=False,regex=False)|q['Código Inep'].str.contains(query.strip(),regex=False);q=q[mask].sort_values(['UF','Escola']);q['Opção']=q.Escola+' · '+q.UF+' / '+q.Município+' · '+q['Código Inep'];
    if q.empty:st.info('Nenhuma escola encontrada no recorte.');return
    if len(q)>200:st.caption(f'{len(q)} escolas encontradas; refine a busca. Exibindo as primeiras 200.');q=q.head(200)
    choice=st.selectbox('Escola',q.Opção.tolist(),key='school_choice');code=q.loc[q.Opção.eq(choice),'Código Inep'].iloc[0];hist=load_base();hist=hist[hist['Código Inep'].eq(code)].sort_values('Ano');last=hist.iloc[-1];scope(f'<b>{last.Escola}</b> · {last.UF} / {last.Município} · código Inep {code}. A trajetória abaixo utiliza todos os anos válidos disponíveis para a escola, independentemente do filtro de anos.')
    metrics([('Último ano observado',str(last.Ano)),('Taxa de abandono observada',pct(last.Abandono)),('Risco observado',last.Risco),('Matrículas',br(last.Matrículas,0)),('Distorção idade-série',pct(last['Distorção idade-série']))]);f=px.line(hist,x='Ano',y='Abandono',markers=True,labels={'Abandono':'Taxa escolar de abandono (%)'},hover_data=['Risco','Matrículas']);f.add_hline(y=6.5,line_dash='dash',line_color=RED);f.add_hline(y=.6,line_dash='dot',line_color=GOLD);f.update_xaxes(dtick=1);chart(f,'Trajetória observada da escola',385,'school_trend');show_table(hist[['Ano','Abandono','Risco','Matrículas','Distorção idade-série','INSE escolar','INSE municipal','Básica','Física','Tecnológica','Pedagógica','Acessibilidade']],'school_history')
    sub('Resultados individuais dos modelos originais · 2025','Previsões do conjunto de teste original, integradas à base pelo código Inep. Não há simulação nem novo treinamento.')
    local=DATA/'Previsoes_2025.csv'
    if not local.exists():st.error('Arquivo de previsões não encontrado na pasta data.');return
    try:preds=parse_predictions(local.read_bytes())
    except Exception as e:st.error(f'Arquivo de previsões não aceito: {e}');return
    r=preds[preds['Código Inep'].eq(code)]
    if r.empty:st.info('Esta escola não consta no teste final de 2025.');return
    r=r.iloc[0]
    metrics([('Taxa observada em 2025',pct(r.Abandono)),('Estimativa XGBoost',pct(r.ABANDONO_PREVISTO)),('Estimativa CatBoost',pct(r.ABANDONO_PREVISTO_CATBOOST)),('Erro absoluto XGBoost (p.p.)',br(abs(r.Abandono-r.ABANDONO_PREVISTO))),('Erro absoluto CatBoost (p.p.)',br(abs(r.Abandono-r.ABANDONO_PREVISTO_CATBOOST)))])
    a,b=st.columns(2)
    with a:
        q=pd.DataFrame({'Resultado':['Observado','Two-part XGBoost','Two-part CatBoost'],'Taxa (%)':[r.Abandono,r.ABANDONO_PREVISTO,r.ABANDONO_PREVISTO_CATBOOST]})
        fig=px.bar(q,x='Resultado',y='Taxa (%)',color='Resultado',color_discrete_sequence=[INK,TEAL,AQUA]);chart(fig,'Taxa observada e estimativas de abandono',350,'school_predictions')
    with b:
        q=pd.DataFrame({'Classe':RISKS,'Escore':[r.SCORE_RISCO_BAIXO,r.SCORE_RISCO_MEDIO,r.SCORE_RISCO_ALTO]});fig=px.bar(q,x='Classe',y='Escore',color='Classe',color_discrete_map=RC);chart(fig,'Escores ponderados do classificador original',350,'school_scores')
    risk={0:'Baixo',1:'Médio',2:'Alto'}
    metrics([('Risco observado',risk[int(r.RISCO_ABANDONO)]),('Estratégia equilibrada',risk[int(r.RISCO_PREVISTO_EQUILIBRADO)]),('Estratégia prioritária',risk[int(r.RISCO_PREVISTO_PRIORITARIO)]),('Argmax',risk[int(r.RISCO_PREVISTO_ARGMAX)]),('Classificação indireta',risk[int(r.RISCO_PREVISTO_INDIRETO)])])
    with st.expander('Componentes da regressão e baselines'):
        metrics([('Probabilidade estimada de ocorrência',pct(100*r.PROB_ABANDONO_POSITIVO)),('Magnitude positiva estimada',pct(r.MAGNITUDE_POSITIVA_PREVISTA)),('Baseline por rede',pct(r.BASELINE_REGRESSAO_REDE)),('Baseline de persistência',pct(r.BASELINE_PERSISTENCIA))])
    st.caption('Estimativas retrospectivas do teste de 2025, não previsões futuras. Os escores ponderados de risco não são probabilidades calibradas. Os alertas não constituem diagnóstico nem indicação automática de intervenção.')

def gallery():
    hero('10 · Acervo e metodologia','Evidências da pesquisa','Figuras originais, desenho experimental, definições e arquivos para consulta.')
    scope('Acervo estático dos resultados executados no notebook original. As figuras desta página não respondem aos filtros da base.')
    meta=pd.read_csv(DATA/'galeria.csv');title=st.selectbox('Figura original',meta.titulo.tolist(),key='gallery_select');row=meta[meta.titulo.eq(title)].iloc[0];st.image(str(DATA/'galeria'/row.arquivo),caption=title,use_container_width=True)
    st.download_button('Baixar figura PNG',(DATA/'galeria'/row.arquivo).read_bytes(),file_name=row.arquivo,mime='image/png',key='gallery_dl')
    sub('Desenho experimental')
    st.markdown('**2022:** treinamento das configurações A–D, análise exploratória e histórico. **2023:** treinamento das configurações iniciais e finais, análise exploratória. **2024:** validação, seleção e otimização. **2025:** teste final. A análise descritiva retrospectiva dos quatro anos foi realizada após a seleção dos modelos, sem alterar seus resultados.')
    st.markdown('**Unidade de análise:** escola-ano. **Desfecho:** taxa de abandono escolar do Ensino Médio regular. **Base:** 119.275 registros integrados; 773 sem taxa válida excluídos, 118.502 válidos. As médias descritivas não ponderam as escolas pelo número de matrículas e não representam a taxa agregada oficial de estudantes.')
    st.markdown('**Fontes institucionais:** Censo Escolar, indicadores educacionais de rendimento, distorção idade-série, esforço docente e INSE do Inep. Indicadores de INSE de 2021 para 2022 e de 2023 para os anos 2023–2025. O painel reproduz resultados do relatório técnico e do notebook, sem retreinamento.')
    show_table(load_table('auditoria_preditores'),'dicionario_modelo','Dicionário de atributos do modelo final.')
    st.download_button('Baixar base analítica compactada (CSV.GZ)',(DATA/'escolas.csv.gz').read_bytes(),file_name='escolas.csv.gz',mime='application/gzip',key='base_download')
    st.caption('Autoria da pesquisa: Nicole Lima Duarte · Ciência de Dados e Inteligência Artificial · IESB · 2026.')

PAGES=['Panorama geral','Análise territorial','Fatores associados','Persistência do abandono','Modelagem preditiva','Classificação de risco','Inteligência artificial explicável','Validação estatística','Consulta escolar','Acervo e metodologia']
DESCRIPTIVE=set(PAGES[:4]+[PAGES[8]])
ICONS=dict(zip(PAGES,[':material/dashboard:',':material/map:',':material/tune:',':material/sync:',':material/query_stats:',':material/target:',':material/lightbulb:',':material/verified:',':material/school:',':material/menu_book:']))

def main():
    global TEAL,PAL,SEQ,ON
    with st.sidebar:
        st.markdown('<div class="logo">A</div>',unsafe_allow_html=True)
        page=st.radio('Navegação',PAGES,key='page',label_visibility='collapsed',format_func=lambda p:ICONS[p])
    idx=PAGES.index(page);sec,on=SECTIONS[idx];TEAL=sec;ON=on
    PAL=[sec]+[c for c in BASE_COLORS if c.lower()!=sec.lower()][:6]
    tips=''.join(f'.st-key-page [data-testid="stRadioOption"]:has(input[value="{i}"])::after{{content:"{p}";}}' for i,p in enumerate(PAGES))
    st.markdown(f'<style>:root{{--sec:{sec};--on:{on};--soft:{mix(sec)};}}{tips}</style>',unsafe_allow_html=True)
    full=load_base()
    if page in DESCRIPTIVE:
        d,ys=filters(full)
        if d.empty or not ys:
            hero('Observatório','Nenhum registro encontrado','Altere os filtros para continuar a análise.');st.warning('Selecione pelo menos um ano e um recorte com observações válidas.');return
        {'Panorama geral':overview,'Análise territorial':territorial,'Fatores associados':factors,'Persistência do abandono':persistence,'Consulta escolar':school}[page](d,ys)
    else:
        {'Modelagem preditiva':modeling,'Classificação de risco':classification,'Inteligência artificial explicável':shap_page,'Validação estatística':validation,'Acervo e metodologia':gallery}[page]()
    st.markdown('<div class="footer"><span><b>Observatório do abandono escolar</b> — Nicole Lima Duarte · IESB · 2026</span><span>Pesquisa acadêmica. Resultados descritivos e modelos observacionais, sem inferência causal.</span></div>',unsafe_allow_html=True)

if __name__=='__main__':main()
