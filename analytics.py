"""Funções analíticas do observatório, independentes da interface Streamlit."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
MEDIA = 'Média das taxas escolares de abandono'
RISKS = ['Baixo', 'Médio', 'Alto']
CONFIGS = ['A', 'B', 'C', 'D', 'D_2023', 'E']
DIMENSIONS = {'REDE':'Rede administrativa','NO_REGIAO':'Região','LOCALIZACAO':'Localização','HISTORICO':'Histórico disponível','INSE_ESCOLAR':'INSE escolar disponível','ESCOLA_CONHECIDA':'Presença no treinamento','RISCO_REAL':'Risco real'}
LABELS = {
    'ABANDONO_LAG_1':'Taxa de abandono do ano anterior','TDI_MED':'Distorção idade-série (TDI)',
    'TDI_LAG_1':'Distorção idade-série anterior','SG_UF':'Unidade federativa','NO_REGIAO':'Região',
    'INSE_ESC_MEDIA':'INSE escolar','INSE_MUN_MEDIA':'INSE municipal','INSE_ESC_AUSENTE':'Ausência de INSE escolar',
    'QT_MAT_MED':'Matrículas no Ensino Médio','QT_TUR_MED':'Turmas de Ensino Médio','TP_DEPENDENCIA':'Rede administrativa',
    'TP_LOCALIZACAO':'Localização','TP_LOCALIZACAO_DIFERENCIADA':'Localização diferenciada',
    'IDX_INFRA_BASICA':'Infraestrutura básica','IDX_INFRA_FISICA':'Infraestrutura física',
    'IDX_INFRA_TECNOLOGICA':'Infraestrutura tecnológica','IDX_INFRA_PEDAGOGICA':'Infraestrutura pedagógica',
    'percentual_acessibilidade (%)':'Acessibilidade','PCT_SALAS_ACESSIVEIS':'Salas acessíveis (%)',
    'PCT_SALAS_CLIMATIZADAS':'Salas climatizadas (%)','MEDIA_ALUNOS_TURMA_EM':'Alunos por turma',
    'LOG_ALUNOS_TURMA_EM':'Log de alunos por turma','MATRICULAS_CRESCIMENTO_LOG':'Crescimento log das matrículas',
    'IED_MEDIO':'IED médio','PCT_IED_ELEVADO':'IED elevado (%)','Media Horas-Aula Diaria (Ensino Medio)':'Horas-aula diárias',
    'QT_PROF_GESTAO':'Profissionais de gestão','IN_BANDA_LARGA':'Banda larga','IN_ALIMENTACAO':'Alimentação escolar',
    'QT_PROF_ASSIST_SOCIAL':'Assistentes sociais','QT_PROF_PSICOLOGO':'Psicólogos','QT_PROF_PEDAGOGIA':'Pedagogos',
    'QT_PROF_COORDENADOR':'Coordenadores','QT_PROF_MONITORES':'Monitores','QT_SALAS_UTILIZADAS':'Salas utilizadas',
    'QT_EQUIP_TV':'Equipamentos de TV','QT_EQUIP_LOUSA_DIGITAL':'Lousas digitais','QT_EQUIP_MULTIMIDIA':'Multimídia',
    'QT_DESKTOP_ALUNO':'Computadores dos alunos','QT_COMP_PORTATIL_ALUNO':'Portáteis dos alunos','QT_TABLET_ALUNO':'Tablets dos alunos',
    'TP_REDE_LOCAL':'Tipo de rede local','CATEGORIA_PRIVADA_TRATADA':'Categoria da escola privada','TIPO_PARCERIA_TRATADO':'Tipo de parceria pública',
}
FACTORS = ['Distorção idade-série','Abandono anterior','TDI anterior','INSE escolar','INSE municipal','Básica','Física','Tecnológica','Pedagógica','Acessibilidade','Salas climatizadas','Salas acessíveis','IED médio','IED elevado','Matrículas','Turmas','Alunos por turma','Horas-aula','Crescimento log','INSE ausente']


def base():
    return pd.read_csv(DATA/'escolas.csv.gz', dtype={'Código Inep':str})


def table(name):
    return pd.read_csv(DATA/'resultados'/f'{name}.csv')


def label(value):
    return LABELS.get(value, value)


def br(x, digits=2):
    if pd.isna(x): return '—'
    return f'{x:,.{digits}f}'.replace(',','@').replace('.',',').replace('@','.')


def pct(x, digits=2):
    return br(x,digits)+'%' if pd.notna(x) else '—'


def summary(df, by):
    """Média não ponderada por escola-ano; zeros e risco são proporções de registros válidos."""
    if isinstance(by,str): by=[by]
    d=df.assign(_zero=df.Abandono.eq(0),_alto=df.Abandono.gt(6.5))
    result=(d.groupby(by,observed=True,dropna=False).agg(**{
        'Registros':('Abandono','size'),MEDIA:('Abandono','mean'),'Mediana':('Abandono','median'),
        'Desvio-padrão':('Abandono','std'),'P95':('Abandono',lambda x:x.quantile(.95)),
        'Abandono zero (%)':('_zero','mean'),'Alto risco (%)':('_alto','mean'),
        'Matrículas':('Matrículas','sum'),'Escolas distintas':('Código Inep','nunique')
    }).reset_index())
    for c in ['Abandono zero (%)','Alto risco (%)']: result[c]*=100
    return result


def select_base(df, years, regions=(), states=(), networks=(), locations=(), municipalities=()):
    mask=df.Ano.isin(years)
    for col, vals in [('Região',regions),('UF',states),('Rede',networks),('Localização',locations),('Município',municipalities)]:
        if len(vals): mask &= df[col].isin(vals)
    return df.loc[mask].copy()


def bins_summary(df, variable, n=5, method='quantis'):
    d=df[[variable,'Abandono']].dropna().copy()
    if d.empty:return pd.DataFrame(columns=['Faixa','Registros',MEDIA,'Valor médio','Mediana'])
    if method=='valores' or d[variable].nunique()==1:
        d['Faixa']=d[variable]
    else:
        d['Faixa']=pd.qcut(d[variable],q=n,duplicates='drop')
        if d['Faixa'].isna().all():d['Faixa']=d[variable]
    q=d.groupby('Faixa',observed=True).agg(Registros=('Abandono','size'),**{MEDIA:('Abandono','mean'),'Valor médio':(variable,'mean'),'Mediana':('Abandono','median')}).reset_index()
    q['Faixa']=q['Faixa'].astype(str)
    return q


def correlations(df, variables=FACTORS):
    rows=[]
    for v in variables:
        d=df[['Abandono',v]].dropna();n=len(d)
        if n>1 and d.Abandono.nunique()>1 and d[v].nunique()>1:
            rows.append({'Atributo':v,'Registros válidos':n,'Pearson':d.Abandono.corr(d[v]),'Spearman':d.Abandono.corr(d[v],method='spearman')})
    return pd.DataFrame(rows,columns=['Atributo','Registros válidos','Pearson','Spearman']).sort_values('Spearman',key=lambda s:s.abs(),ascending=False)


def cohort(df, years):
    """Somente escolas com observações em todos os anos selecionados, sob o recorte atual."""
    years=sorted(set(years));w=df.pivot(index='Código Inep',columns='Ano',values='Abandono').reindex(columns=years).dropna()
    if not years:return w,pd.DataFrame(),pd.DataFrame()
    change=w[years[-1]]-w[years[0]]
    hist=pd.DataFrame({'Situação':['Redução','Sem alteração','Aumento'],'Escolas':[(change<0).sum(),(change==0).sum(),(change>0).sum()]})
    counts=w.gt(6.5).sum(axis=1).value_counts().reindex(range(len(years)+1),fill_value=0).rename_axis('Anos em alto risco').reset_index(name='Escolas')
    return w,hist,counts


def risk_class(values):
    return np.select([values<=.6,values<=6.5],RISKS[:2],default='Alto')


def risk_transition(df):
    d=df.loc[df['Abandono anterior'].notna()]
    if d.empty:return pd.DataFrame(0,index=RISKS,columns=RISKS)
    return pd.crosstab(pd.Series(risk_class(d['Abandono anterior']),name='Anterior'),pd.Series(risk_class(d.Abandono),name='Atual')).reindex(index=RISKS,columns=RISKS,fill_value=0)


def predictions_validate(df, reference):
    """Importa apenas o conjunto completo original de teste, conferindo chaves e alvos."""
    needed=['CO_ENTIDADE','NU_ANO_CENSO','taxa de abandono','ABANDONO_PREVISTO','PROB_ABANDONO_POSITIVO','MAGNITUDE_POSITIVA_PREVISTA','SCORE_RISCO_BAIXO','SCORE_RISCO_MEDIO','SCORE_RISCO_ALTO']
    miss=set(needed)-set(df.columns)
    if miss:raise ValueError('Colunas ausentes: '+', '.join(sorted(miss)))
    d=df.copy();d['Código Inep']=d.CO_ENTIDADE.astype(str).str.replace(r'\.0$','',regex=True)
    for col in needed[1:]:
        d[col]=pd.to_numeric(d[col],errors='coerce')
    if d[needed[1:]].isna().any().any():raise ValueError('Valores numéricos inválidos ou ausentes.')
    if not d.NU_ANO_CENSO.eq(2025).all() or d['Código Inep'].duplicated().any():raise ValueError('O arquivo deve conter uma linha por escola em 2025.')
    ref=reference.loc[reference.Ano.eq(2025)].copy()
    if set(d['Código Inep'])!=set(ref['Código Inep']):raise ValueError('O conjunto de códigos Inep não coincide com o teste completo de 2025 (30.073 escolas).')
    cols=[c for c in d.columns if c not in ref.columns or c=='Código Inep']
    merged=ref.merge(d[cols],on='Código Inep',validate='one_to_one')
    if not np.allclose(merged.Abandono,merged['taxa de abandono'],atol=1e-6):raise ValueError('As taxas reais não coincidem com a base original.')
    scores=merged[['SCORE_RISCO_BAIXO','SCORE_RISCO_MEDIO','SCORE_RISCO_ALTO']].to_numpy()
    if not np.isfinite(scores).all() or (scores<0).any() or (scores>1).any() or not np.allclose(scores.sum(axis=1),1,atol=1e-4):raise ValueError('Escores fora do intervalo ou sem soma unitária.')
    for col in ['ABANDONO_PREVISTO','MAGNITUDE_POSITIVA_PREVISTA']:
        if not merged[col].between(0,100).all():raise ValueError(f'{col} fora de [0,100].')
    if not merged.PROB_ABANDONO_POSITIVO.between(0,1).all():raise ValueError('Probabilidade de ocorrência inválida.')
    if not np.allclose(merged.ABANDONO_PREVISTO,merged.PROB_ABANDONO_POSITIVO*merged.MAGNITUDE_POSITIVA_PREVISTA,atol=1e-4,rtol=1e-5):raise ValueError('A identidade da regressão em duas etapas não foi satisfeita.')
    if not np.isclose(np.sqrt(np.mean((merged.Abandono-merged.ABANDONO_PREVISTO)**2)),3.438330,atol=.0002):raise ValueError('RMSE do arquivo não coincide com o resultado documentado do XGBoost.')
    real=np.select([merged.Abandono.le(.6),merged.Abandono.le(6.5)],[0,1],default=2)
    for threshold,expected in [(.4,3197),(.25,5326)]:
        if int((scores[:,2]>=threshold).sum())!=expected:raise ValueError('Número de alertas não coincide com o cenário documentado.')
    return merged
