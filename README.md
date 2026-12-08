# Observatório do Abandono Escolar — versão final

Aplicação Streamlit baseada na versão v4, com as previsões originais do teste de 2025 incorporadas. Não inclui simulação nem novo treinamento.

## Execução

Instale as dependências de `requirements.txt` e execute `python -m streamlit run app.py` na pasta do projeto. Para publicação no Streamlit Community Cloud, envie todos os arquivos (incluindo `.streamlit` e `data`) ao repositório e selecione `app.py` como arquivo principal.

## Validação

O CSV original contém 30.073 escolas e 27 colunas. As chaves e taxas reais coincidem com a base de teste. MAE e RMSE de XGBoost e CatBoost e as quatro matrizes de confusão foram conferidos. O aplicativo mantém as estimativas retrospectivas separadas de previsões futuras. Não foi realizado teste visual do servidor neste ambiente.
