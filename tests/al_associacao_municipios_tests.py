from datetime import date, datetime
from unittest import TestCase

from segmentation.segmenters.al_associacao_municipios import (
    ALAssociacaoMunicipiosSegmenter,
)
from tasks.utils import get_territory_slug

AMA_HEADER = "ASSOCIAÇÃO DOS MUNICÍPIOS ALAGOANOS"

# Trecho do diário 2700000/2023-12-14 (ato AB3183D9), em que o cabeçalho
# de Barra de São Miguel quebra a UF na linha seguinte: "BARRA DE SÃO MIGUEL/"
# e "AL.".
GAZETTE_TEXT_BARRA_DE_SAO_MIGUEL = f"""{AMA_HEADER}

ESTADO DE ALAGOAS

PREFEITURA MUNICIPAL DE BARRA DE SÃO MIGUEL

SECRETARIA MUNICIPAL DE ADMIN., FINANÇAS E

PLANEJAMENTO

APOSTILAMENTO

Código Identificador:5B50F539

ESTADO DE ALAGOAS

PREFEITURA MUNICIPAL DE BARRA DE SÃO MIGUEL/

AL.

PRIMEIRO TERMO DE APOSTILA

CONTRATO Nº 13/2022

Código Identificador:AB3183D9
"""


class ALAssociacaoMunicipiosSegmenterTests(TestCase):
    def setUp(self):
        self.territories = [
            {
                "id": "2700607",
                "territory_name": "Barra de São Miguel",
                "state_code": "AL",
                "state": "Alagoas",
            }
        ]
        self.segmenter = ALAssociacaoMunicipiosSegmenter(self.territories)

    def test_normalize_keeps_slash_al_without_space(self):
        self.assertEqual(
            self.segmenter._normalize_territory_name("VIÇOSA/AL"),
            "VIÇOSA",
        )

    def test_normalize_strips_slash_al_split_across_lines(self):
        raw_name = "BARRA DE SÃO MIGUEL/ \n\nAL. "
        clean_name = self.segmenter._normalize_territory_name(raw_name)

        self.assertEqual(clean_name, "BARRA DE SÃO MIGUEL")
        self.assertEqual(
            get_territory_slug(clean_name, "AL"),
            "albarrasaomiguel",
        )

    def test_split_gazette_with_barra_de_sao_miguel_header_broken_before_al(self):
        territory_to_text_map = self.segmenter.split_text_by_territory(
            GAZETTE_TEXT_BARRA_DE_SAO_MIGUEL
        )

        self.assertEqual(list(territory_to_text_map), ["albarrasaomiguel"])
        self.assertIn(
            "PREFEITURA MUNICIPAL DE BARRA DE SÃO MIGUEL/",
            territory_to_text_map["albarrasaomiguel"],
        )
        self.assertIn(
            "PRIMEIRO TERMO DE APOSTILA",
            territory_to_text_map["albarrasaomiguel"],
        )

    def test_get_gazette_segments_resolves_barra_de_sao_miguel(self):
        gazette = {
            "id": "al-associacao-2023-12-14",
            "territory_name": "Alagoas",
            "source_text": GAZETTE_TEXT_BARRA_DE_SAO_MIGUEL,
            "date": date(2023, 12, 14),
            "edition_number": "1",
            "is_extra_edition": False,
            "power": "executive_legislative",
            "file_checksum": "abc",
            "scraped_at": datetime(2023, 12, 14),
            "created_at": datetime(2023, 12, 14),
            "processed": False,
            "file_path": (
                "2700000/2023-12-14/ab3183d921f7bb119a6a253e6dc59dc6fb07a367.pdf"
            ),
            "file_url": "",
            "state_code": "AL",
            "territory_id": "2700000",
            "file_raw_txt": "",
            "url": "",
        }

        segments = self.segmenter.get_gazette_segments(gazette)

        self.assertEqual(len(segments), 1)
        self.assertEqual(segments[0]["territory_id"], "2700607")
        self.assertEqual(segments[0]["territory_name"], "Barra de São Miguel")
