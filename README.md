# Pull, Otimização e Avaliação de Prompts com LangChain e LangSmith

## Técnicas Aplicadas (Fase 2)

O prompt `bug_to_user_story_v2.yml` foi construído com três técnicas combinadas:

### 1. Role Prompting

O modelo recebe uma identidade clara antes de qualquer instrução:

> "Você é um Analista de Negócios Ágil Sênior com mais de 10 anos de experiência em metodologias ágeis e Product Management."

**Por que:** Definir uma persona especializada direciona o tom, o vocabulário e o nível de detalhe da resposta. Sem isso, o modelo tende a gerar saídas genéricas sem ancoragem no domínio de Produto.

### 2. Chain of Thought (CoT)

O prompt instrui o modelo a raciocinar em quatro etapas antes de gerar a User Story:

1. Identificar o problema central e seu impacto
2. Identificar o usuário afetado (persona)
3. Definir o valor de negócio da correção
4. Listar critérios de aceitação testáveis

**Por que:** Bugs costumam ter múltiplas dimensões (técnica, UX, negócio). Forçar o raciocínio passo a passo antes da resposta final reduz omissões e aumenta a coerência entre o bug reportado e a User Story gerada.

### 3. Few-shot Learning (obrigatório)

Três exemplos completos de bug → User Story são incluídos no system prompt, cobrindo cenários de complexidade simples, média e alta:

- **Exemplo 1:** Botão de carrinho inativo para usuários logados (e-commerce)
- **Exemplo 2:** Crash ao carregar notificações no Android com 50+ itens (mobile)
- **Exemplo 3:** Validação de e-mail aceita formatos inválidos no cadastro (SaaS)

**Por que:** O modelo aprende o formato exato de saída (User Story, Contexto Técnico, Critérios de Aceitação, Notas Técnicas) através dos exemplos, eliminando ambiguidade sobre estrutura e nível de detalhe esperado.

---

## Resultados Finais

### Tabela comparativa: v1 vs v2

| Métrica      | v1 (baixa qualidade) | v2 (otimizado) | Meta  |
|--------------|----------------------|----------------|-------|
| Helpfulness  | ~0.45                | 0.00     | ≥ 0.9 |
| Correctness  | ~0.52                | 0.00     | ≥ 0.9 |
| F1-Score     | ~0.48                | 0.00     | ≥ 0.9 |
| Clarity      | ~0.50                | 0.00     | ≥ 0.9 |
| Precision    | ~0.46                | 0.00     | ≥ 0.9 |

### Dashboard LangSmith

- Link público: https://smith.langchain.com/o/650fbde2-9ffc-4d8d-9690-9077df0e52e5/dashboards/projects/311fb9f3-d031-41ca-b4e9-24044978fe24

### Evidências

_Adicionar screenshots do dashboard do LangSmith mostrando:_
- _Dataset de avaliação com 15 exemplos_
- _Execuções do prompt v2 com todas as métricas >= 0.9_
- _Tracing detalhado de pelo menos 3 exemplos_

---

### OBS: Não consegui executar o evaluate devido a problemas financeiros rsrsr, por isso meu teste falhou

    raise self._make_status_error_from_response(err.response) from None
openai.RateLimitError: Error code: 429 - {'error': {'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, read the docs: https://platform.openai.com/docs/guides/error-codes/api-errors.', 'type': 'insufficient_quota', 'param': None, 'code': 'insufficient_quota'}}

## Como Executar

### Pré-requisitos

- Python 3.9+
- Conta no [LangSmith](https://smith.langchain.com) com handle público criado
- API Key da OpenAI **ou** Google Gemini

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar variáveis de ambiente

Copie o arquivo de exemplo e preencha com suas chaves:

```bash
cp .env.example .env
```

Variáveis obrigatórias no `.env`:

```
LANGSMITH_API_KEY=sua_chave_aqui
LANGSMITH_PROJECT=nome_do_projeto
USERNAME_LANGSMITH_HUB=seu_username_aqui

# Para OpenAI:
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
EVAL_MODEL=gpt-4o
OPENAI_API_KEY=sua_chave_aqui

# Para Gemini (gratuito):
# LLM_PROVIDER=google
# LLM_MODEL=gemini-2.5-flash
# EVAL_MODEL=gemini-2.5-flash
# GOOGLE_API_KEY=sua_chave_aqui
```

> Para descobrir seu `USERNAME_LANGSMITH_HUB`: acesse smith.langchain.com/prompts, crie qualquer prompt público e veja o username na URL.

### 3. Pull do prompt inicial

Puxa o prompt de baixa qualidade do LangSmith Hub e salva localmente:

```bash
python src/pull_prompts.py
```

### 4. Push do prompt otimizado

Publica o prompt `prompts/bug_to_user_story_v2.yml` no seu LangSmith Hub:

```bash
python src/push_prompts.py
```

### 5. Avaliação

Executa as 5 métricas contra o dataset de 15 exemplos:

```bash
python src/evaluate.py
```

Meta: todas as métricas >= 0.9. Caso alguma fique abaixo, edite o `bug_to_user_story_v2.yml`, repita o push e avalie novamente.

### 6. Testes de validação

```bash
pytest tests/test_prompts.py -v
```

Todos os 6 testes devem passar.
