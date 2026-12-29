from datetime import date, datetime
from time import perf_counter
from unittest import TestCase

import tasks.utils.territories as territories_utils
from segmentation.segmenters import ESAssociacaoMunicipiosSegmenter
from tasks.utils import get_territory_slug

CITIES = {
    "3200102": "Afonso Cláudio",
    "3200607": "Aracruz",
    "3201407": "Castelo",
    "3204807": "São José do Calçado",
    "3205101": "Viana",
}
TERRITORIES = [
    {"id": "3200000", "territory_name": "Associação ES", "state_code": "ES"},
    {"id": "2700102", "territory_name": "Castelo", "state_code": "AL"},
    *(
        {"id": id, "territory_name": name, "state_code": "ES"}
        for id, name in CITIES.items()
    ),
]

PAGE_HEADER = """2
DOM/ES - Edição Nº3.125
quarta-feira, 11 de Novembro de 2026
"""

CURRENT_LAYOUT = f"""DIÁRIO OFICIAL DOS MUNICÍPIOS
{PAGE_HEADER}
Prefeituras
Afonso Cláudio
Decreto
DECRETO FICTÍCIO Nº 1
Endereço da obra:
Castelo
Telefone (00) 0000-0000
Protocolo 1000001

Castelo
Portaria
PORTARIA FICTÍCIA Nº 2
Membros da comissão:
Viana
Pessoa Fictícia
Secretária Municipal Protocolo 1000002
Viana
Aviso de Licitação
AVISO FICTÍCIO Nº 3
{PAGE_HEADER}
continuação do aviso de Viana
Protocolo 1000003

Câmaras
Aracruz
Lei
LEI FICTÍCIA Nº 4
Protocolo 1000004

Entidades Municipais
Fundo Municipal de Saúde de
Castelo
Contrato
CONTRATO FICTÍCIO DO FUNDO Nº 5
Protocolo 1000005

Licitações
Prefeituras
Afonso Cláudio
Dispensa de Licitação
DISPENSA FICTÍCIA Nº 6
Protocolo 1000006

São Josédo Calçado
Coleta de Preços
COLETA FICTÍCIA Nº 7
Protocolo 1000007
"""

OLD_LAYOUT = """www.diariomunicipal.es.gov.br
Vitória/ES
SUMÁRIO
Afonso Cláudio
Prefeitura ............ 4
01/03/2021 (Segunda-feira)
DOM/ES - Edição N° 1716
www.diariomunicipal.es.gov.br
Página 3
Consórcios Intermunicipais
Consórcio Fictício
ATA FICTÍCIA Nº 1
01/03/2021 (Segunda-feira)
DOM/ES - Edição N° 1716
www.diariomunicipal.es.gov.br
Página 4
Afonso Cláudio
Prefeitura
CONVÊNIO FICTÍCIO Nº 2
Município de
Castelo
01/03/2021 (Segunda-feira)
DOM/ES - Edição N° 1716
www.diariomunicipal.es.gov.br
Página 5
continuação do convênio
01/03/2021 (Segunda-feira)
DOM/ES - Edição N° 1716
www.diariomunicipal.es.gov.br
Página 6
Viana
Câmara Municipal
PORTARIA FICTÍCIA Nº 3
"""


class ESAssociacaoMunicipiosSegmenterTests(TestCase):
    def setUp(self):
        territories_utils._territory_slug_to_data_map = {}
        self.addCleanup(territories_utils._territory_slug_to_data_map.clear)
        self.segmenter = ESAssociacaoMunicipiosSegmenter(TERRITORIES)

    def split(self, text):
        segments = self.segmenter.split_text_by_territory(text)
        names = {get_territory_slug(name, "ES"): name for name in CITIES.values()}
        return {names[slug]: segment for slug, segment in segments.items()}

    def test_finds_every_city_of_the_current_layout(self):
        self.assertEqual(
            {"Afonso Cláudio", "Castelo", "Viana", "Aracruz", "São José do Calçado"},
            set(self.split(CURRENT_LAYOUT)),
        )

    def test_city_name_inside_an_act_does_not_start_a_segment(self):
        segments = self.split(CURRENT_LAYOUT)

        self.assertIn("Telefone (00) 0000-0000", segments["Afonso Cláudio"])
        self.assertIn("Pessoa Fictícia", segments["Castelo"])
        self.assertNotIn("Pessoa Fictícia", segments["Viana"])

    def test_act_that_continues_on_the_next_page_stays_with_its_city(self):
        self.assertIn(
            "continuação do aviso de Viana", self.split(CURRENT_LAYOUT)["Viana"]
        )

    def test_joins_the_sections_in_which_a_city_appears(self):
        segment = self.split(CURRENT_LAYOUT)["Afonso Cláudio"]

        self.assertIn("DECRETO FICTÍCIO Nº 1", segment)
        self.assertIn("DISPENSA FICTÍCIA Nº 6", segment)

    def test_municipal_entities_do_not_enter_any_city(self):
        segments = self.split(CURRENT_LAYOUT)

        self.assertFalse(
            any("CONTRATO FICTÍCIO DO FUNDO" in text for text in segments.values())
        )

    def test_accepts_city_without_the_end_of_the_previous_act(self):
        text = CURRENT_LAYOUT.replace("Protocolo 1000001\n", "")

        self.assertIn("PORTARIA FICTÍCIA Nº 2", self.split(text)["Castelo"])

    def test_accepts_city_without_the_act_type(self):
        text = CURRENT_LAYOUT.replace("Castelo\nPortaria\n", "Castelo\n")

        self.assertIn("PORTARIA FICTÍCIA Nº 2", self.split(text)["Castelo"])

    def test_page_header_repeated_on_the_same_line(self):
        header = "Vitória, quinta-feira, 22 de Setembro de 2022"
        text = CURRENT_LAYOUT.replace(
            "Protocolo 1000001\n\nCastelo\nPortaria",
            f"{header} {header}\nCastelo\nTipo de Ato Novo",
        )

        self.assertIn("PORTARIA FICTÍCIA Nº 2", self.split(text)["Castelo"])

    def test_long_lines_do_not_slow_down_the_search(self):
        long_lines = "\n".join(["1" * 5000 + "x", "Protocolo " * 500, "a " * 5000])
        text = CURRENT_LAYOUT.replace("DECRETO FICTÍCIO Nº 1", long_lines)

        start = perf_counter()
        self.split(text)

        self.assertLess(perf_counter() - start, 2)

    def test_entity_name_broken_in_two_lines_is_not_a_city(self):
        text = CURRENT_LAYOUT.replace(
            "Endereço da obra:\nCastelo\nTelefone (00) 0000-0000",
            "Serviço Autônomo de Água e Esgoto de\nCastelo\nContrato\nCONTRATO 8",
        )

        self.assertIn("CONTRATO 8", self.split(text)["Afonso Cláudio"])

    def test_lines_that_repeat_marks_of_the_gazette_inside_an_act(self):
        """O ato segue inteiro com a cidade dele, e as outras não se perdem"""
        expected = set(self.split(CURRENT_LAYOUT))
        for lines in (
            "Edital disponível em\nwww.diariomunicipal.es.gov.br",
            "Órgãos atendidos:\nConsórcios Intermunicipais",
            "Órgãos atendidos:\nEntidades Municipais",
            "12\nViana\nMaria Fictícia",
            "Processo Protocolo 123\nViana",
            "Processo Protocolo 2026001234\nViana",
        ):
            with self.subTest(lines):
                act = f"DECRETO FICTÍCIO Nº 1\n{lines}\nfim do decreto"
                segments = self.split(
                    CURRENT_LAYOUT.replace("DECRETO FICTÍCIO Nº 1", act)
                )

                self.assertEqual(expected, set(segments))
                self.assertIn(act, segments["Afonso Cláudio"])

    def test_page_number_between_the_page_header_and_the_city(self):
        text = CURRENT_LAYOUT.replace(
            "Protocolo 1000001\n\nCastelo\nPortaria",
            "quarta-feira, 11 de Novembro de 2026\n2\nCastelo\nTipo de Ato Novo",
        )

        self.assertIn("PORTARIA FICTÍCIA Nº 2", self.split(text)["Castelo"])

    def test_ignores_the_pdf_bookmarks_that_tika_adds_to_the_end(self):
        bookmarks = "Atos\nPrefeituras\nCastelo\nPortaria\nAracruz\nLei\n_Hlk1\n"

        self.assertEqual(
            self.split(CURRENT_LAYOUT), self.split(f"{CURRENT_LAYOUT}\n{bookmarks}")
        )

    def test_ignores_the_pdf_bookmarks_of_the_old_layout(self):
        text = f"{OLD_LAYOUT}Assinado digitalmente pelo DIO - DEPARTAMENTO\n"

        self.assertEqual(self.split(text), self.split(f"{text}_GoBack\n_Hlk1\n"))

    def test_old_layout(self):
        segments = self.split(OLD_LAYOUT)

        self.assertEqual({"Afonso Cláudio", "Viana"}, set(segments))
        self.assertIn("continuação do convênio", segments["Afonso Cláudio"])
        self.assertNotIn("ATA FICTÍCIA", segments["Afonso Cláudio"])
        self.assertIn("PORTARIA FICTÍCIA Nº 3", segments["Viana"])

    def test_old_layout_with_a_protocol_number_inside_an_act(self):
        text = OLD_LAYOUT.replace("Município de\n", "Protocolo 1000009\nMunicípio de\n")

        self.assertIn("PORTARIA FICTÍCIA Nº 3", self.split(text)["Viana"])

    def test_text_without_cities(self):
        for text in ("", "SUPLEMENTO\nCastelo\nProtocolo 1000001\n"):
            with self.subTest(text), self.assertLogs(level="WARNING") as logs:
                gazette = {
                    "source_text": text,
                    "file_path": "3200000/2026-11-11/edicao",
                }

                self.assertEqual([], self.segmenter.get_gazette_segments(gazette))
                self.assertIn("3200000/2026-11-11/edicao", logs.output[0])

    def test_segment_metadata(self):
        gazette = {
            "id": 1,
            "territory_name": "Associação ES",
            "source_text": CURRENT_LAYOUT,
            "date": date(2026, 11, 11),
            "edition_number": "3125",
            "is_extra_edition": False,
            "power": "executive_legislative",
            "file_checksum": "checksum da edição",
            "scraped_at": datetime(2026, 11, 11, 10),
            "created_at": datetime(2026, 11, 11, 10),
            "processed": False,
            "file_path": "3200000/2026-11-11/edicao",
            "file_url": "https://exemplo.org/edicao",
            "state_code": "ES",
            "territory_id": "3200000",
            "file_raw_txt": "3200000/2026-11-11/edicao.txt",
            "url": "https://exemplo.org/edicao",
        }

        segments = {
            segment["territory_name"]: segment
            for segment in self.segmenter.get_gazette_segments(gazette)
        }

        self.assertEqual("3201407", segments["Castelo"]["territory_id"])
        self.assertTrue(segments["Castelo"]["processed"])
        self.assertEqual(date(2026, 11, 11), segments["Castelo"]["date"])
        self.assertEqual(
            len(segments), len({s["file_checksum"] for s in segments.values()})
        )
