"""Exemplo didático com códigos previamente normalizados."""


def comparar_cnaes(anteriores, atuais, *, vinculo_confirmado, dados_completos):
    if not vinculo_confirmado or not dados_completos:
        return {"status": "revisar"}

    anteriores, atuais = set(anteriores), set(atuais)
    return {
        "status": "comparado",
        "inclusoes": sorted(atuais - anteriores),
        "remocoes_para_sinalizar": sorted(anteriores - atuais),
    }
