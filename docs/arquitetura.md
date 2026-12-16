# Decisões de arquitetura

[Voltar ao estudo de caso](../README.md)

## Por que separar a atualização das consultas?

A equipe pode incluir uma empresa hoje, mesmo que a Receita ainda não tenha publicado uma nova competência. Separar os dois processos permite conferir essa empresa com a versão disponível sem baixar novamente a base nacional. O resultado deve indicar a competência e sinalizar quando não há informação suficiente.

## Por que consultar uma cópia local?

O lote de clientes permanece no ambiente interno. O sistema baixa os arquivos públicos e consulta uma base indexada. O custo dessa escolha é reservar espaço para a importação e acompanhar a defasagem dos dados. Em uma atualização, a versão em construção pode ocupar disco ao mesmo tempo que a ativa e a anterior.

## O que acontece quando uma atualização falha?

| Situação | Comportamento previsto |
|---|---|
| Arquivo ausente na publicação | Interromper a importação e preservar a base válida |
| Nova publicação na mesma competência | Comparar os metadados para detectar a alteração |
| Banco novo com falha de integridade | Manter a versão anterior em uso |
| Empresa com vínculo ambíguo | Encaminhar o caso para revisão |
| Alteração de atividade já tributada | Sinalizar a mudança e preservar o histórico |

## Como avaliar o piloto?

Comparar o mesmo conjunto de empresas em duas execuções, uma manual e outra assistida. Registrar tempo ativo, tempo de processamento, divergências e correções. Revisar também uma amostra dos cadastros classificados como inalterados para detectar mudanças que passaram despercebidas.

O exemplo público isola a comparação de conjuntos. Ele pressupõe códigos normalizados e uma avaliação prévia da qualidade dos dados. Não grava planilhas nem determina enquadramento tributário.
