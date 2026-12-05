from datetime import date, datetime
from unittest import TestCase

import segmentation.factory as segmentation_factory
import tasks.utils.territories as territories_utils
from segmentation import get_segmenter
from segmentation.segmenters import (
    ALAssociacaoMunicipiosSegmenter,
    MGAssociacaoMunicipiosSegmenter,
    PRAssociacaoMunicipiosSegmenter,
    RJAssociacaoMunicipiosSegmenter,
    RSAssociacaoMunicipiosSegmenter,
    SPAssociacaoMunicipiosSegmenter,
)
from tasks.utils.text import get_checksum


def _make_territories():
    return [
        # AL
        {
            "id": "2704302",
            "territory_name": "Maceió",
            "state_code": "AL",
            "state": "Alagoas",
        },
        # RS
        {
            "id": "4300109",
            "territory_name": "Agudo",
            "state_code": "RS",
            "state": "Rio Grande do Sul",
        },
        {
            "id": "4307708",
            "territory_name": "Estrela",
            "state_code": "RS",
            "state": "Rio Grande do Sul",
        },
        {
            "id": "4307815",
            "territory_name": "Estrela Velha",
            "state_code": "RS",
            "state": "Rio Grande do Sul",
        },
        {
            "id": "4311239",
            "territory_name": "Lajeado do Bugre",
            "state_code": "RS",
            "state": "Rio Grande do Sul",
        },
        {
            "id": "4314407",
            "territory_name": "Pelotas",
            "state_code": "RS",
            "state": "Rio Grande do Sul",
        },
        {
            "id": "4316972",
            "territory_name": "Santa Margarida do Sul",
            "state_code": "RS",
            "state": "Rio Grande do Sul",
        },
        {
            "id": "4317103",
            "territory_name": "Sant'Ana do Livramento",
            "state_code": "RS",
            "state": "Rio Grande do Sul",
        },
        {
            "id": "4319752",
            "territory_name": "São Vendelino",
            "state_code": "RS",
            "state": "Rio Grande do Sul",
        },
        {
            "id": "4322004",
            "territory_name": "Triunfo",
            "state_code": "RS",
            "state": "Rio Grande do Sul",
        },
        # PR
        {
            "id": "4103024",
            "territory_name": "Boa Esperança do Iguaçu",
            "state_code": "PR",
            "state": "Paraná",
        },
        {
            "id": "4104006",
            "territory_name": "Campina Grande do Sul",
            "state_code": "PR",
            "state": "Paraná",
        },
        {
            "id": "4105409",
            "territory_name": "Chopinzinho",
            "state_code": "PR",
            "state": "Paraná",
        },
        {
            "id": "4113205",
            "territory_name": "Lapa",
            "state_code": "PR",
            "state": "Paraná",
        },
        {
            "id": "4121307",
            "territory_name": "Rancho Alegre",
            "state_code": "PR",
            "state": "Paraná",
        },
        {
            "id": "4121356",
            "territory_name": "Rancho Alegre D'Oeste",
            "state_code": "PR",
            "state": "Paraná",
        },
        # SP
        {
            "id": "3505401",
            "territory_name": "Barra do Turvo",
            "state_code": "SP",
            "state": "São Paulo",
        },
        {
            "id": "3523909",
            "territory_name": "Itu",
            "state_code": "SP",
            "state": "São Paulo",
        },
        {
            "id": "3530508",
            "territory_name": "Mococa",
            "state_code": "SP",
            "state": "São Paulo",
        },
        # RJ
        {
            "id": "3301603",
            "territory_name": "Duas Barras",
            "state_code": "RJ",
            "state": "Rio de Janeiro",
        },
        {
            "id": "3301801",
            "territory_name": "Engenheiro Paulo de Frontin",
            "state_code": "RJ",
            "state": "Rio de Janeiro",
        },
        {
            "id": "3302809",
            "territory_name": "Mendes",
            "state_code": "RJ",
            "state": "Rio de Janeiro",
        },
        {
            "id": "3306206",
            "territory_name": "Vassouras",
            "state_code": "RJ",
            "state": "Rio de Janeiro",
        },
        # MG
        {
            "id": "3100104",
            "territory_name": "Abadia dos Dourados",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3101300",
            "territory_name": "Alagoa",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3115300",
            "territory_name": "Catas Altas",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3115409",
            "territory_name": "Catas Altas da Noruega",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3121902",
            "territory_name": "Diogo de Vasconcelos",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3137106",
            "territory_name": "Lagoa Formosa",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3149002",
            "territory_name": "Pedra do Anta",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3157203",
            "territory_name": "Santa Bárbara",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3157401",
            "territory_name": "Santa Bárbara do Tugúrio",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3164704",
            "territory_name": "São Sebastião do Paraíso",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3165008",
            "territory_name": "São Tiago",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
        {
            "id": "3165206",
            "territory_name": "São Tomé das Letras",
            "state_code": "MG",
            "state": "Minas Gerais",
        },
    ]


def _make_gazette(territory_id: str, state_code: str, source_text: str):
    return {
        "id": "gazette-1",
        "territory_name": f"Associação {state_code}",
        "source_text": source_text,
        "date": date(2026, 12, 4),
        "edition_number": "4470",
        "is_extra_edition": False,
        "power": "executive_legislative",
        "file_checksum": "original-checksum",
        "scraped_at": datetime(2026, 12, 4, 8, 0, 0),
        "created_at": datetime(2026, 12, 4, 8, 5, 0),
        "processed": False,
        "file_path": f"{state_code.lower()}_associacao/2026-12-04/edicao.pdf",
        "file_url": f"https://example.com/{state_code.lower()}/edicao.pdf",
        "state_code": state_code,
        "territory_id": territory_id,
        "file_raw_txt": f"https://example.com/{state_code.lower()}/edicao.txt",
        "url": f"https://example.com/{state_code.lower()}/edicao.pdf",
    }


class SigpubSegmentationTests(TestCase):
    def setUp(self):
        segmentation_factory._segmenter_instances.clear()
        territories_utils._territory_slug_to_data_map = {}
        self.territories = _make_territories()

    def tearDown(self):
        segmentation_factory._segmenter_instances.clear()
        territories_utils._territory_slug_to_data_map = {}

    def test_factory_returns_expected_segmenters(self):
        expected = {
            "2700000": ALAssociacaoMunicipiosSegmenter,
            "3100000": MGAssociacaoMunicipiosSegmenter,
            "3300000": RJAssociacaoMunicipiosSegmenter,
            "3500000": SPAssociacaoMunicipiosSegmenter,
            "4100000": PRAssociacaoMunicipiosSegmenter,
            "4300000": RSAssociacaoMunicipiosSegmenter,
        }
        for territory_id, segmenter_cls in expected.items():
            segmenter = get_segmenter(territory_id, self.territories)
            self.assertIsInstance(segmenter, segmenter_cls)
            self.assertIs(get_segmenter(territory_id, self.territories), segmenter)

    def test_factory_raises_for_unknown_territory_id(self):
        with self.assertRaises(KeyError):
            get_segmenter("9999999", self.territories)

    def test_rs_famurs_segmentation_and_metadata(self):
        banner = (
            "Rio Grande do Sul, 4 de Dezembro de 2026 • "
            "Diário Oficial dos Municípios do Estado do Rio Grande do Sul • ANO XVIII | Nº 4470"
        )
        source_text = f"""
{banner}

Expediente:
Federação das Associações de Municípios do Rio Grande do
Sul - FAMURS

ESTADO DO RIO GRANDE DO SUL
CONSÓRCIO INTERMUNICIPAL CENTRO-SUL

CONSÓRCIO INTERMUNICIPAL CENTRO-SUL
REGISTRO DE PREÇOS Nº 10/2026

Publicado por:
João Silva

Código Identificador:AAA11111

ESTADO DO RIO GRANDE DO SUL
MUNICÍPIO DE AGUDO

SECRETARIA DE ADMINISTRAÇÃO
DECRETO Nº 100/2026

Publicado por:
Maria Souza

Código Identificador:BBB22222

{banner}

www.diariomunicipal.com.br/famurs 2

ESTADO DO RIO GRANDE DO SUL
PREFEITURA MUNICIPAL DE LAJEADO DO BUGRE

GABINETE DO PREFEITO
DECRETO MUNICIPAL Nº 95/2026

ESTADO DO RIO GRANDE DO SUL
PREFEITURA MUNICIPAL LAJEADO DO BUGRE
C.N.P.J.: 92.410.448/0001-00
Município: LAJEADO DO BUGRE

DECRETO Nº 95/2026, de 27 de Outubro de 2026.

Publicado por:
Carlos Santos

Código Identificador:CCC33333

ESTADO DO RIO GRANDE DO SUL
PREFEITURA MUNICIPAL DE TRIUNFO

SECRETARIA MUNICIPAL DE COMPRAS
AVISO DE LICITAÇÃO

Publicado por:
Ana Costa

Código Identificador:DDD44444

ESTADO DO RIO GRANDE DO SUL
CONSÓRCIO DOS MUNICÍPIOS DA REGIÃO METROPOLITANA DE PORTO ALEGRE

SETOR DE LICITAÇÃO
TERMO DE ACEITE Nº 19/2026

Publicado por:
Pedro Lima

Código Identificador:EEE55555

ESTADO DO RIO GRANDE DO SUL
PREFEITURA MUNICIPAL DE SANTA MARGARIDA DO

SUL

ADMINISTRAÇÃO E FAZENDA
PORTARIA N° 419/2026

Publicado por:
Lucas Dias

Código Identificador:FFF66666

ESTADO DO RIO GRANDE DO SUL
PREFEITURA MUNICIPAL DE SANTANA DO

LIVRAMENTO

PROCURADORIA JURÍDICA MUNICIPAL
PORTARIA Nº 01/2026

Publicado por:
Paula Alves

Código Identificador:11122233

ESTADO DO RIO GRANDE DO SUL
MUNICIPIO DE SÃO VENDELINO

SECRETARIA MUNICIPAL DA ADMINISTRAÇÃO
DECRETO Nº 50/2026

Publicado por:
Bruno Reis

Código Identificador:44455566

{banner}

www.diariomunicipal.com.br/famurs 332

\t\t2026-12-03T18:27:13-0300
\tVox Tecnologia
"""
        gazette = _make_gazette("4300000", "RS", source_text)
        segmenter = get_segmenter("4300000", self.territories)
        segments = segmenter.get_gazette_segments(gazette)
        by_id = {s["territory_id"]: s for s in segments}

        self.assertEqual(
            set(by_id.keys()),
            {"4300109", "4311239", "4322004", "4316972", "4317103", "4319752"},
        )
        self.assertEqual(by_id["4316972"]["territory_name"], "Santa Margarida do Sul")
        self.assertEqual(by_id["4317103"]["territory_name"], "Sant'Ana do Livramento")
        self.assertEqual(by_id["4319752"]["territory_name"], "São Vendelino")

        lajeado = by_id["4311239"]
        self.assertIn("PREFEITURA MUNICIPAL LAJEADO DO BUGRE", lajeado["source_text"])
        self.assertNotIn("www.diariomunicipal.com.br/famurs", lajeado["source_text"])
        self.assertTrue(lajeado["processed"])
        self.assertEqual(lajeado["file_checksum"], get_checksum(lajeado["source_text"]))
        self.assertEqual(lajeado["date"], gazette["date"])
        self.assertEqual(lajeado["edition_number"], gazette["edition_number"])
        self.assertEqual(lajeado["file_path"], gazette["file_path"])
        self.assertEqual(lajeado["url"], gazette["url"])

        for seg in segments:
            self.assertNotIn("CONSÓRCIO INTERMUNICIPAL", seg["source_text"])
            self.assertNotIn("CONSÓRCIO DOS MUNICÍPIOS", seg["source_text"])
            self.assertNotIn("Expediente:", seg["source_text"])
            self.assertNotIn("Vox Tecnologia", seg["source_text"])
            self.assertTrue(seg["source_text"].startswith(banner))

    def test_pr_amp_segmentation_wrapped_prefix_collision_and_merged_acts(self):
        banner = (
            "Paraná, 4 de Dezembro de 2026 • "
            "Diário Oficial dos Municípios do Paraná • ANO XV | Nº 3671"
        )
        source_text = f"""
{banner}

Expediente:
AMP - Associação dos Municípios do Paraná

ESTADO DO PARANÁ
CIEDEPAR - CONSORCIO INTERMUNICIPAL DE

EDUCACAO E ENSINO DO PARANA

GABINETE DO PRESIDENTE
EXTRATO DE ATA

Publicado por:
Maria Teste

Código Identificador:1111AAAA

ESTADO DO PARANÁ
MUNICÍPIO DE CHOPINZINHO

DIVISÃO DE LICITAÇÕES E CONTRATOS
CONTRATO Nº 382/2026

Publicado por:
José Teste

Código Identificador:2222BBBB

•

{banner}

www.diariomunicipal.com.br/amp 171

ESTADO DO PARANÁ
PREFEITURA MUNICIPAL DE LAPA

CÂMARA MUNICIPAL DA LAPA
ATO Nº 10/2026

Publicado por:
Joana Teste

Código Identificador:3333CCCC

ESTADO DO PARANÁ
PREFEITURA MUNICIPAL DE RANCHO ALEGRE D'

OESTE

ADMINISTRAÇÃO
AVISO PREGÃO ELETRÔNICO Nº 044/2026

Publicado por:
Pedro Teste

Código Identificador:4444DDDD

ESTADO DO PARANÁ
AMP - ASSOCIAÇÃO DOS MUNICÍPIOS DO PARANÁ

GABINETE DO PRESIDENTE
RESOLUÇÃO Nº 007/2026

Publicado por:
Paulo Teste

Código Identificador:5555EEEE

ESTADO DO PARANÁ
PREFEITURA MUNICIPAL DE RANCHO ALEGRE D' OESTE

SAÚDE
PORTARIA 393/2026

Publicado por:
Pedro Teste

Código Identificador:6666FFFF

ESTADO DO PARANÁ
PREFEITURA MUNICIPAL DE CAMPINA GRANDE DO

SUL

SETOR DE COMPRAS
DECRETO N° 2806/2026

Publicado por:
Clara Teste

Código Identificador:7777AAAA
"""
        gazette = _make_gazette("4100000", "PR", source_text)
        segmenter = get_segmenter("4100000", self.territories)
        segments = segmenter.get_gazette_segments(gazette)
        by_id = {s["territory_id"]: s for s in segments}

        # Must resolve to Rancho Alegre D'Oeste (4121356), NOT Rancho Alegre (4121307)
        self.assertEqual(
            set(by_id.keys()), {"4105409", "4113205", "4121356", "4104006"}
        )
        self.assertNotIn("4121307", by_id)

        rancho = by_id["4121356"]
        self.assertEqual(rancho["territory_name"], "Rancho Alegre D'Oeste")
        self.assertIn("AVISO PREGÃO ELETRÔNICO Nº 044/2026", rancho["source_text"])
        self.assertIn("PORTARIA 393/2026", rancho["source_text"])
        self.assertIn("Código Identificador:4444DDDD", rancho["source_text"])
        self.assertIn("Código Identificador:6666FFFF", rancho["source_text"])
        self.assertNotIn("AMP - ASSOCIAÇÃO", rancho["source_text"])
        self.assertNotIn("CIEDEPAR", rancho["source_text"])

    def test_sp_apm_segmentation_multi_acts_errata_and_index_trim(self):
        banner = (
            "São Paulo, 4 de Dezembro de 2026 • "
            "Diário Oficial dos Municípios do Estado de São Paulo • ANO XVII | Nº 3738"
        )
        source_text = f"""
{banner}

Expediente:
Associação Paulista de Municípios - APM

ESTADO DE SÃO PAULO
MUNICÍPIO DE BARRA DO TURVO

CÂMARA MUNICIPAL DE BARRA DO TURVO
ERRATA DO TERMO DE RATIFICAÇÃO Nº 21/2026

Onde se lê: Código Identificador:00000000, leia-se o correto.

Publicado por:
Servidor Um

Código Identificador:83C506F3

SECRETARIA MUNICIPAL DE GOVERNO
DECRETO Nº 12/2026

Publicado por:
Servidor Dois

Código Identificador:15D37487

ESTADO DE SÃO PAULO
PREFEITURA MUNICIPAL DE ITÚ

GABINETE DO PREFEITO
PORTARIA Nº 01/2026

Publicado por:
Servidor Três

Código Identificador:99887766

{banner}

www.diariomunicipal.com.br/apm 4

\tEstado de São PauloMUNICÍPIO DE BARRA DO TURVO
\tCÂMARA MUNICIPAL DE BARRA DO TURVOERRATA
"""
        gazette = _make_gazette("3500000", "SP", source_text)
        segmenter = get_segmenter("3500000", self.territories)
        segments = segmenter.get_gazette_segments(gazette)
        by_id = {s["territory_id"]: s for s in segments}

        self.assertEqual(set(by_id.keys()), {"3505401", "3523909"})
        barra = by_id["3505401"]
        self.assertIn("Código Identificador:83C506F3", barra["source_text"])
        self.assertIn("Código Identificador:15D37487", barra["source_text"])
        self.assertNotIn("PREFEITURA MUNICIPAL DE ITÚ", barra["source_text"])

        itu = by_id["3523909"]
        self.assertEqual(itu["territory_name"], "Itu")
        self.assertIn("Código Identificador:99887766", itu["source_text"])
        self.assertNotIn("Estado de São PauloMUNICÍPIO", itu["source_text"])

    def test_rj_aemerj_segmentation_merges_sections_and_ignores_consorcio_and_camara(
        self,
    ):
        banner = (
            "Rio de Janeiro, 4 de Dezembro de 2026 • "
            "Diário Oficial dos Municípios do Estado do Rio de Janeiro • ANO XVIII | Nº 4259"
        )
        source_text = f"""
{banner}

Expediente:
Associação Estadual de Municípios do Rio de Janeiro - AEMERJ

ESTADO DO RIO DE JANEIRO
CONSÓRCIO CENTRO SUL I

DIRETORIA EXECUTIVA
EDITAL DE CONVOCAÇÃO

Publicado por:
Secretário Consórcio

Código Identificador:3B0B7850

ESTADO DO RIO DE JANEIRO
CÂMARA MUNICIPAL DE ENGENHEIRO PAULO DE FRONTIN

PRESIDÊNCIA
PORTARIA Nº 05/2026

Publicado por:
Presidente Câmara

Código Identificador:00112233

ESTADO DO RIO DE JANEIRO
PREFEITURA MUNICIPAL DE ENGENHEIRO PAULO DE

FRONTIN

GABINETE DO PREFEITO
LEI MUNICIPAL Nº 1814/2026

Publicado por:
Servidor Frontin

Código Identificador:D9533191

ESTADO DO RIO DE JANEIRO
PREFEITURA MUNICIPAL DE MENDES

COMISSÃO PERMANENTE DE LICITAÇÃO
PREGÃO ELETRÔNICO Nº 004/2026

ESTADO DO RIO DE JANEIRO
MUNICIPIO DE MENDES
SECRETARIA MUNICIPAL DE ADMINISTRAÇÃO
AVISO DE DISPENSA Nº 007/2026

Publicado por:
Servidor Mendes

Código Identificador:D56567A6

ESTADO DO RIO DE JANEIRO
PREFEITURA MUNICIPAL DE VASSOURAS

PREFEITURA MUNICIPAL DE VASSOURAS
DECRETO N° 6.374/2026

Publicado por:
Servidor Vassouras

Código Identificador:3897051D

ESTADO DO RIO DE JANEIRO
PREFEITURA MUNICIPAL DE MENDES

GABINETE DO PREFEITO
PORTARIA Nº 550/2026

Publicado por:
Servidor Mendes

Código Identificador:A4C0152A

http://www.diariomunicipal.com.br/aemerj 14

\tEstado do Rio de JaneiroConsórcio Centro Sul I
"""
        gazette = _make_gazette("3300000", "RJ", source_text)
        segmenter = get_segmenter("3300000", self.territories)
        segments = segmenter.get_gazette_segments(gazette)
        by_id = {s["territory_id"]: s for s in segments}

        self.assertEqual(set(by_id.keys()), {"3301801", "3302809", "3306206"})
        mendes = by_id["3302809"]
        self.assertIn("PREGÃO ELETRÔNICO Nº 004/2026", mendes["source_text"])
        self.assertIn("AVISO DE DISPENSA Nº 007/2026", mendes["source_text"])
        self.assertIn("PORTARIA Nº 550/2026", mendes["source_text"])
        self.assertNotIn("CONSÓRCIO CENTRO SUL I", mendes["source_text"])
        self.assertNotIn("Presidente Câmara", mendes["source_text"])

    def test_mg_amm_segmentation_variants_and_ignored_entities(self):
        banner = (
            "Minas Gerais, 4 de Dezembro de 2026 • "
            "Diário Oficial dos Municípios Mineiros • ANO XVIII | Nº 4415"
        )
        source_text = f"""
{banner}

Expediente:
Associação Mineira de Municípios - AMM-MG

ESTADO DE MINAS GERAIS
ACISPES - AGENCIA DE COOPERAÇÃO

INTERMUNICIPAL EM SAUDE PÉ DE SERRA

EXTRATO DE CONTRATO

Publicado por:
Pessoa A

Código Identificador:10000001

ESTADO DE MINAS GERAIS
CÂMARA MUNICIPAL DE ARCOS

CÂMARA MUNICIPAL DE ARCOS
TERMO ADITIVO

Publicado por:
Pessoa B

Código Identificador:10000002

ESTADO DE MINAS GERAIS
PREFEITURA DE ABADIA DOS DOURADOS

SETOR DE LICITAÇÃO
EXTRATO DE CONTRATOS

Publicado por:
Pessoa C

Código Identificador:10000003

___________________________________________________

{banner}

http://www.diariomunicipal.com.br/amm-mg 32

ESTADO DE MINAS GERAIS
PREFEITURA DE ALAGOA

PROCURADORIA
AVISO DE RATIFICAÇÃO

Publicado por:
Pessoa D

Código Identificador:10000004

ESTADO DE MINAS GERAIS
PREFEITURA MUNICIPAL DE CATAS ALTAS DA

NORUEGA

GABINETE DO PREFEITO
PRC 101/2026

Publicado por:
Pessoa E

Código Identificador:10000005

ESTADO DE MINAS GERAIS
PREFEITURA MUNICIPAL DIOGO DE VASCONCELOS

SECRETARIA MUNICIPAL
EXTRATO Nº 10/2026

Publicado por:
Pessoa F

Código Identificador:10000006

ESTADO DE MINAS GERAIS
PREFEITURA MUNICIPAL DE PEDRA DO ANTA-MG

PREFEITURA MUNICIPAL DE PEDRA DO ANTA - MG
EXTRATO DE HOMOLOGAÇÃO

Publicado por:
Pessoa G

Código Identificador:10000007

ESTADO DE MINAS GERAIS
PREFEITURA MUNICIPAL DE SANTA BÁRBARA DO

TUGÚRIO

GABINETE DO PREFEITO
PORTARIA Nº 05/2026

Publicado por:
Pessoa H

Código Identificador:10000008

ESTADO DE MINAS GERAIS
PREFEITURA MUNIIPAL DE SÃO TIAGO

SETOR DE LICITAÇÕES E CONTRATOS
PROCESSO Nº 0153/2026

Publicado por:
Pessoa I

Código Identificador:10000009

ESTADO DE MINAS GERAIS
PREFEITURA DE SÃO THOMÉ DAS LETRAS

GABINETE DO PREFEITO
DECRETO Nº 20/2026

Publicado por:
Pessoa J

Código Identificador:10000010

ESTADO DE MINAS GERAIS
PREVBOC - INSTITUTO MUNICIPAL DE PREVIDÊNCIA

DOS SERVIDORES PÚBLICOS DE BOCAIUVA

EXTRATO DE CONTRATO

Publicado por:
Pessoa K

Código Identificador:10000011

ESTADO DE MINAS GERAIS
SAAE - SERVIÇO AUTÔNOMO DE ÁGUA E ESGOTO DE

PIRAPORA

SETOR DE LICITAÇÕES

Publicado por:
Pessoa L

Código Identificador:10000012
"""
        gazette = _make_gazette("3100000", "MG", source_text)
        segmenter = get_segmenter("3100000", self.territories)
        segments = segmenter.get_gazette_segments(gazette)
        by_id = {s["territory_id"]: s for s in segments}

        self.assertEqual(
            set(by_id.keys()),
            {
                "3100104",  # Abadia dos Dourados
                "3101300",  # Alagoa
                "3115409",  # Catas Altas da Noruega (NOT Catas Altas 3115300)
                "3121902",  # Diogo de Vasconcelos
                "3149002",  # Pedra do Anta
                "3157401",  # Santa Bárbara do Tugúrio (NOT Santa Bárbara 3157203)
                "3165008",  # São Tiago
                "3165206",  # São Tomé das Letras
            },
        )
        self.assertNotIn("3115300", by_id)
        self.assertNotIn("3157203", by_id)

        for seg in segments:
            self.assertNotIn("ACISPES", seg["source_text"])
            self.assertNotIn("CÂMARA MUNICIPAL DE ARCOS", seg["source_text"])
            self.assertNotIn("PREVBOC", seg["source_text"])
            self.assertNotIn("SAAE - SERVIÇO", seg["source_text"])

    def test_empty_and_ignored_only_gazettes_return_empty_list(self):
        segmenter = get_segmenter("4300000", self.territories)
        self.assertEqual(
            segmenter.get_gazette_segments(_make_gazette("4300000", "RS", "")),
            [],
        )

        ignored_only = """
Rio Grande do Sul, 4 de Dezembro de 2026 • Diário Oficial

ESTADO DO RIO GRANDE DO SUL
CONSÓRCIO INTERMUNICIPAL CENTRO-SUL

REGISTRO DE PREÇOS

Código Identificador:AAAA1111
"""
        self.assertEqual(
            segmenter.get_gazette_segments(
                _make_gazette("4300000", "RS", ignored_only)
            ),
            [],
        )

    def test_minimal_text_without_banner_or_codigo_identificador(self):
        minimal = """
ESTADO DE SÃO PAULO
PREFEITURA MUNICIPAL DE MOCOCA

GABINETE DO PREFEITO
PORTARIA Nº 01/2026
"""
        segmenter = get_segmenter("3500000", self.territories)
        segments = segmenter.get_gazette_segments(
            _make_gazette("3500000", "SP", minimal)
        )
        self.assertEqual(len(segments), 1)
        self.assertEqual(segments[0]["territory_id"], "3530508")
        self.assertTrue(segments[0]["source_text"].startswith("ESTADO DE SÃO PAULO"))

    def test_unknown_municipality_raises_key_error_without_prefix_misattribution(
        self,
    ):
        # Use a fixture with Santa Bárbara (3157203) ONLY, omitting Santa Bárbara do Tugúrio
        subset = [
            t
            for t in self.territories
            if t["state_code"] == "MG" and t["id"] == "3157203"
        ]
        source_text = """
ESTADO DE MINAS GERAIS
PREFEITURA MUNICIPAL DE SANTA BÁRBARA DO

TUGÚRIO

GABINETE DO PREFEITO
PORTARIA Nº 01/2026

Código Identificador:12345678
"""
        segmenter = get_segmenter("3100000", subset)
        with self.assertRaises(KeyError):
            segmenter.get_gazette_segments(_make_gazette("3100000", "MG", source_text))
