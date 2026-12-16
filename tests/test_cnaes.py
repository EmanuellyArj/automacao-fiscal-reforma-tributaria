import unittest

from examples.cnaes import comparar_cnaes


class Comparacao(unittest.TestCase):
    def comparar(self, antes, depois, vinculo=True, completos=True):
        return comparar_cnaes(antes, depois, vinculo_confirmado=vinculo,
                              dados_completos=completos)

    def test_mudanca(self):
        self.assertEqual(self.comparar(["A", "B"], ["A", "C"]),
                         {"status": "comparado", "inclusoes": ["C"],
                          "remocoes_para_sinalizar": ["B"]})

    def test_reordenacao_e_duplicatas(self):
        self.assertEqual(self.comparar(["A", "B"], ["B", "A", "A"]),
                         {"status": "comparado", "inclusoes": [],
                          "remocoes_para_sinalizar": []})

    def test_vinculo_ambiguo(self):
        self.assertEqual(self.comparar(["A"], ["B"], vinculo=False),
                         {"status": "revisar"})

    def test_dados_incompletos(self):
        self.assertEqual(self.comparar(["A"], [], completos=False),
                         {"status": "revisar"})
