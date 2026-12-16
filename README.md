# Consulta CNPJ | Automação de rotinas fiscais

Como conferir milhares de cadastros sem transformar uma informação ausente em uma conclusão fiscal errada?

Desenvolvi o Consulta CNPJ para que uma equipe fiscal possa consultar o Simples Nacional e as atividades econômicas de empresas em lote, identificar divergências e concentrar a revisão humana nos casos que exigem julgamento.

**Python · FastAPI · SQLite · Excel · Automação de processos**  
**Estágio** · Piloto com testes sintéticos. A carga nacional e os ganhos operacionais em produção ainda precisam ser medidos.

[Decisões técnicas](docs/arquitetura.md) · [Exemplo em Python](examples/cnaes.py) · [Testes](tests/test_cnaes.py)

## O problema

Uma empresa pode ter várias filiais e cada estabelecimento pode exercer atividades diferentes. Na conferência manual, a equipe precisa localizar o CNPJ, consultar a situação no Simples, comparar o CNAE principal e os secundários e registrar as alterações na planilha. O trabalho se repete mesmo quando nada mudou.

Um erro sutil tem impacto direto na qualidade da entrega. Se uma filial não aparece na base consultada, marcar a empresa como “não optante” cria uma conclusão sem evidência. Por isso, o sistema distingue **não localizado**, **não informado**, **CNPJ inválido** e **não optante**.

## A decisão estratégica

Separei o trabalho em duas rotinas que mudam em ritmos diferentes.

| Rotina | Decisão | Benefício esperado |
|---|---|---|
| Atualizar os dados oficiais | Conferir a competência e os metadados dos arquivos antes de baixar o lote | Evitar transferir e processar novamente uma publicação inalterada |
| Conferir a carteira de clientes | Comparar a planilha com a última base validada mesmo sem nova publicação | Incluir novos cadastros entre duas competências da Receita |

O planejamento prevê verificar a fonte às 3h e conferir a planilha às 6h, às segundas e quintas. O agendamento em produção ainda depende de implantação. A frequência de verificação não torna a base pública uma consulta em tempo real. Cada resultado precisa ser interpretado conforme a competência exibida.

## Por que consultar a Receita diretamente em vez de pedir os dados a uma IA?

A pergunta “esta empresa é optante?” precisa de um registro verificável para aquele CNPJ e aquela competência. Uma resposta fluente pode soar conclusiva mesmo quando a fonte está desatualizada, incompleta ou se refere a outro estabelecimento.

Uma IA com acesso à fonte oficial poderia ajudar a localizar o registro. Para esta tarefa, porém, os campos já estão estruturados e as regras de associação são conhecidas. Uma consulta SQL permite reproduzir a decisão, testar casos extremos e manter a lista de clientes dentro do ambiente da organização.

| Pergunta | Evidência usada pelo sistema |
|---|---|
| A empresa consta como optante? | Indicador da tabela do Simples associado à raiz do CNPJ, após verificar a existência do estabelecimento |
| Quais atividades pertencem à filial? | CNAEs do estabelecimento identificado pelo CNPJ completo |
| A atividade deixou de constar? | Diferença entre os conjuntos de códigos, com vínculo confirmado e dados completos |

A IA poderia ajudar futuramente a explicar uma divergência para o analista. A classificação continuaria vinculada ao registro oficial. Quando a decisão exige a situação vigente no dia, a equipe deve confirmar a informação no [Portal do Simples Nacional](https://www8.receita.fazenda.gov.br/SimplesNacional/).

## Ganho de produtividade

Antes, o esforço acompanha a quantidade de cadastros. Com a comparação em lote, o objetivo é que o tempo da equipe acompanhe principalmente o número de **exceções**.

**Exemplo ilustrativo de um lote de 500 empresas**

| Etapa | Premissa | Tempo da equipe |
|---|---|---:|
| Conferência manual | 500 empresas × 1 minuto | 8h20 |
| Preparação e conferência do lote automatizado | 10 minutos por lote | 10 min |
| Revisão das divergências | 25 casos × 2 minutos | 50 min |
| **Economia potencial por lote** | **500 − 60 minutos** | **7h20 (88%)** |

Esses valores são uma simulação de esforço humano, sem incluir processamento em segundo plano. Para medir o ganho real, o piloto deve comparar lotes equivalentes, registrar o tempo de trabalho ativo, a quantidade de exceções e o retrabalho após revisão.

### Desempenho medido em laboratório

| Consulta | Mediana para 10.000 entradas |
|---|---:|
| Simples Nacional e SIMEI | 68 ms |
| CNAEs | 115 ms |

Medi a função de consulta em Python 3.12 e SQLite no Linux, em 11 execuções por modalidade. O lote repetia quatro identificadores sintéticos, sendo um ausente da base. O teste avalia a lógica com dados em cache. Não representa 10 mil empresas distintas, o tamanho da base nacional, a importação, a rede ou o tempo de exportação para Excel.

## Como funciona

```mermaid
flowchart TD
    A[Dados abertos da Receita] --> B{Publicação mudou?}
    B -->|Sim| C[Baixar e validar arquivos]
    C --> D{Nova base íntegra?}
    D -->|Sim| E[Ativar nova versão]
    D -->|Não| F[Preservar versão válida]
    B -->|Não| F
    E --> G[(Base de consulta)]
    F --> G
    G --> H[Consultas em lote]
    G --> I[Conferência da planilha]
    I --> J[Alterações confirmadas]
    I --> K[Pendências para revisão]
```

A aplicação usa **FastAPI** para atender o navegador, **SQLite** para consultar uma versão local dos dados e **openpyxl** para trabalhar com planilhas. A nova base é construída separadamente. Após a validação, o sistema troca a versão ativa e conserva a anterior para recuperação.

### Um exemplo de regra de negócio

![Comparação ilustrativa de atividades fictícias antes e depois da atualização](assets/comparacao.svg)

Se a empresa tinha as atividades A e B e passa a apresentar A e C, o robô preserva A, registra C para análise e sinaliza B no histórico. O enquadramento tributário anterior permanece preservado. Se os dados estiverem incompletos, a remoção fica pendente.

```python
def comparar_cnaes(anteriores, atuais, *, vinculo_confirmado, dados_completos):
    if not vinculo_confirmado or not dados_completos:
        return {"status": "revisar"}

    anteriores, atuais = set(anteriores), set(atuais)
    return {
        "status": "comparado",
        "inclusoes": sorted(atuais - anteriores),
        "remocoes_para_sinalizar": sorted(anteriores - atuais),
    }
```

Trecho didático simplificado. A rotina de escrita também exige autorização, backup e validação do arquivo. A alteração automática da planilha real permanece em homologação.

## Como testar a regra

Com Python 3.10 ou superior, execute na raiz do repositório. O exemplo usa apenas a biblioteca padrão e dispensa acesso à Receita ou a arquivos de clientes.

```bash
python -m unittest discover -s tests -v
```

## Validação e limites

Testes com dados sintéticos cobrem importação de 22 arquivos, republicação da mesma competência, falha de download, preservação da base anterior, CNPJs duplicados, vínculos ambíguos e reexecução sem duplicar alterações. A homologação com o volume nacional e o acesso simultâneo de várias estações permanecem pendentes.

Este repositório apresenta as decisões técnicas e de negócio do projeto. O código operacional, os arquivos de clientes, as credenciais e a infraestrutura interna ficam fora do portfólio público.

## Fontes oficiais

- [Receita Federal — leiaute dos dados abertos do CNPJ](https://www.gov.br/receitafederal/dados/cnpj-metadados.pdf)
- [Receita Federal — Nota COCAD nº 47/2024 sobre os dados abertos do CNPJ](https://www.gov.br/receitafederal/dados/nota_cocad_no_47_2024.pdf)
