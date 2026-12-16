# Automação Fiscal Aplicada à Reforma Tributária

Para analisar o impacto da reforma tributária nos custos de um cliente com 200 fornecedores, a equipe fiscal podia gastar **3 horas e 20 minutos só consultando CNPJs**. Ao fim desse trabalho, ainda faltava fazer a análise.

Foi aí que identifiquei uma oportunidade de automação. A equipe entrava no Portal do Simples Nacional, consultava um fornecedor por vez e registrava o resultado. Cada consulta levava cerca de um minuto. Parecia pouco, até considerar que um cliente costumava ter entre 50 e 200 fornecedores e que o escritório atendia uma carteira de 300 a 500 clientes.

Ao acompanhar essa dificuldade, antecipei que repetir o processo a cada nova simulação da reforma consumiria uma parcela importante do tempo da equipe. Propus a automação e conduzi o projeto desde o mapeamento da rotina até o desenvolvimento e os testes do piloto.

## Duas perguntas que a equipe precisava responder

### Como o perfil dos fornecedores pode afetar os custos do cliente?

Para avaliar o potencial de aproveitamento de créditos de IBS e CBS e simular cenários de custo, a equipe precisava primeiro conhecer o perfil tributário dos fornecedores de cada cliente.

Desenvolvi uma consulta em lote. O analista importa a planilha de fornecedores, seleciona a coluna de CNPJs e recebe os resultados para trabalhar no Excel. A ferramenta identifica a situação no Simples Nacional, sinaliza duplicidades e separa os cadastros que precisam de conferência.

Uma decisão importante foi preservar a diferença entre **“não localizado”** e **“não optante”**. Se um fornecedor não aparece na base consultada, a equipe precisa investigar o motivo antes de incluí-lo em uma simulação. O cálculo dos créditos e do impacto nos custos continua com o analista.

### Quais serviços merecem uma análise tributária mais detalhada?

A segunda demanda dizia respeito aos próprios clientes do escritório. A equipe precisava conferir as atividades econômicas de cada estabelecimento para identificar serviços que mereciam análise de tratamento diferenciado, inclusive possíveis reduções de alíquotas de IBS e CBS.

A consulta reúne o CNAE principal e os secundários de cada estabelecimento. Também desenvolvi uma rotina para comparar essas atividades com as que a equipe já analisou na planilha fiscal.

Imagine que um cliente mantenha a atividade A, retire B e inclua C. A equipe pode concentrar a revisão em C e verificar o que aconteceu com B, preservando o histórico do trabalho anterior. Se o cadastro estiver incompleto, a rotina encaminha o caso para conferência.

![Comparação ilustrativa das atividades A, B e C](assets/comparacao.svg)

O CNAE orienta a triagem. Para concluir a análise, a equipe ainda precisa verificar qual serviço o cliente efetivamente prestou e quais critérios se aplicam à operação.

## Quanto tempo estava em jogo?

Usei o tempo médio informado pela equipe para estimar o esforço de uma rodada de consultas por cliente.

| Fornecedores consultados | Tempo manual estimado a 1 minuto por CNPJ |
|---:|---:|
| 50 | 50 minutos |
| 100 | 1 hora e 40 minutos |
| 200 | 3 horas e 20 minutos |

**Esses números representam o esforço manual que a automação pode reduzir.** Ainda é preciso medir o tempo de preparar o arquivo, processar o lote e revisar as pendências. Por isso, não extrapolei a estimativa para toda a carteira do escritório.

| Antes | Com a automação |
|---|---|
| Abrir o portal e consultar cada fornecedor | Importar uma lista e consultar o lote |
| Transcrever os resultados para a planilha | Exportar os resultados com a competência da base |
| Conferir as atividades de cada estabelecimento uma a uma | Revisar as diferenças e os cadastros incompletos |

Para medir o ganho real, defini uma comparação entre lotes equivalentes, acompanhando o tempo da equipe, as correções necessárias e a quantidade de casos que exigiram revisão. Uma amostra dos registros sem alteração também precisa ser conferida para identificar divergências que a automação possa ter deixado passar.

## Por que fui direto à Receita Federal em vez de usar IA na busca?

Se um cliente questionar por que determinado fornecedor entrou em uma simulação, o analista precisa conseguir recuperar o registro e informar a competência consultada. Essa necessidade orientou a escolha da tecnologia.

A Receita já publica os dados em campos estruturados. Para localizar a opção pelo Simples e as atividades de um estabelecimento, eu podia consultar esses campos diretamente e testar o que acontecia quando um registro faltava. Usar um modelo de linguagem como intermediário acrescentaria uma etapa de validação a cada resposta.

Com a base processada internamente, a lista de fornecedores também permanece no ambiente do escritório. A contrapartida é a defasagem entre publicações. Por isso, a ferramenta mostra a competência dos dados e a equipe pode recorrer ao [Portal do Simples Nacional](https://www8.receita.fazenda.gov.br/SimplesNacional/) quando precisa confirmar a situação na data da análise.

## Como desenvolvi e testei a solução

Usei **Python** para automatizar a coleta e a conferência, **SQLite** para consultar os dados, **FastAPI** para atender a interface no navegador e **openpyxl** para trabalhar com Excel.

Separei a atualização da base oficial da conferência da carteira. Assim, quando o escritório recebe uma nova lista de fornecedores, pode consultá-la com a última competência disponível sem baixar novamente a base nacional.

[Decisões de arquitetura](docs/arquitetura.md) · [Exemplo da comparação de CNAEs](examples/cnaes.py) · [Testes automatizados](tests/test_cnaes.py)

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
