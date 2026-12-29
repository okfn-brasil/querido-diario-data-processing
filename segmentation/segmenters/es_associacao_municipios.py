import logging
import re
import unicodedata
from typing import Any, Dict, Iterator, List, Optional, Tuple

from segmentation.base import AssociationSegmenter, GazetteSegment
from tasks.utils import get_checksum, get_territory_data, get_territory_slug


class ESAssociacaoMunicipiosSegmenter(AssociationSegmenter):
    """
    Separa por município o DOM/ES, o diário da Associação dos Municípios do
    Estado do Espírito Santo (AMUNES).

    O nome do município aparece sozinho em uma linha. Como a mesma linha também
    ocorre no corpo dos atos (endereços, tabelas, assinaturas), ela só vale como
    título quando as linhas vizinhas confirmam. O diário teve dois formatos:

    - até meados de 2021, cada município abre uma página. O título vem depois de
      "Página N" e antes de "Prefeitura", "Câmara Municipal" ou outro órgão;
    - depois disso, os municípios ficam dentro das seções "Prefeituras" e
      "Câmaras". O título vem depois do "Protocolo N" que encerra o ato anterior.
      Também vale depois do cabeçalho da página ou do nome da seção, se o tipo do
      ato vem em seguida. Sem nenhuma dessas marcas, vale só antes de um tipo de
      ato conhecido.

    Os consórcios ficam fora dos segmentos. As entidades municipais (fundos,
    institutos de previdência, serviços de água) também ficam fora no formato
    atual, em que têm seção própria. No antigo, vinham na página do município.
    """

    STATE_CODE = "ES"

    CITY_SECTIONS = {"Prefeituras", "Câmaras"}
    OTHER_SECTIONS = {"Entidades Municipais", "Consórcios Intermunicipais"}

    OLD_LAYOUT_SITE = "www.diariomunicipal.es.gov.br"
    RE_OLD_PAGE_NUMBER = re.compile(r"Página \d+")
    RE_PAGE_HEADER_PART = re.compile(
        r"""
        DOM/ES\s-\sEdição\sN[º°]\s?[\d.]+                               # DOM/ES - Edição Nº3.125
        |(?:Vitória,\s)?\w+(?:-feira)?,\s\d{1,2}\sde\s\w+\sde\s\d{4}  # quarta-feira, 11 de Novembro de 2026
        |www\.amunes\.es\.gov\.br
        """,
        re.VERBOSE,
    )
    RE_PAGE_NUMBER = re.compile(r"\d{1,4}")
    # Às vezes o protocolo fica na mesma linha da assinatura. O número do diário tem 6
    # ou 7 dígitos, o que o separa de protocolos citados nos atos
    RE_ACT_END = re.compile(r"(?:.*\s)?Protocolo \d{6,7}")
    RE_SIGNATURE = re.compile(r"Assinado digitalmente pelo DIO.*")
    # Tipo do ato: linha curta, iniciada por maiúscula, sem números nem pontuação
    RE_ACT_TYPE = re.compile(r"[A-ZÀ-Ú][a-zà-ú]+(?:[ /-][A-Za-zÀ-ú/]+){0,6}")
    KNOWN_ACT_TYPES = {
        "Aditivo",
        "Adiamento de Licitação",
        "Adjudicação e/ou Homologação",
        "Apostilamento",
        "Ata Registro de Preço",
        "Ata de Registro de Preço",
        "Aviso de Licitação",
        "Cancelamento de Licitação",
        "Chamada Pública",
        "Coleta de Preços",
        "Comunicado",
        "Comunicados",
        "Contrato",
        "Convocação",
        "Convênio",
        "Decreto",
        "Deliberação",
        "Despacho",
        "Dispensa de Licitação",
        "Edital",
        "Errata",
        "Inexigibilidade de Licitação",
        "Instrução de Serviço",
        "Intimação",
        "Lei",
        "Ordem de Fornecimento",
        "Ordem de Serviço",
        "Outros Atos Oficiais",
        "Pesquisa de Preço",
        "Portaria",
        "Relatório",
        "Relatórios",
        "Resolução",
        "Resultado de Licitação",
        "Revogação de Licitação",
        "Suspensão de Licitação",
        "Termos",
    }
    # Nome de órgão quebrado em duas linhas: "Fundo Municipal de Saúde de" / "Castelo"
    RE_UNFINISHED_NAME = re.compile(r".*\b(?:d[aeo]s?|e)")

    def get_gazette_segments(self, gazette: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Returns a list of dicts with the gazettes metadata
        """
        territory_to_text_map = self.split_text_by_territory(gazette["source_text"])
        if not territory_to_text_map:
            logging.warning(f"No city found in {gazette['file_path']}")
        return [
            self.build_segment(territory_slug, segment_text, gazette).__dict__
            for territory_slug, segment_text in territory_to_text_map.items()
        ]

    def split_text_by_territory(self, text: str) -> Dict[str, str]:
        """
        Segment a association text by territory
        and returns a dict with the territory name and the text segment
        """
        lines = text.splitlines()
        if self._is_old_layout(lines):
            lines = self._remove_pdf_bookmarks(lines, self.RE_SIGNATURE)
            marks = self._find_old_layout_marks(lines)
        else:
            lines = self._remove_pdf_bookmarks(
                lines, self.RE_ACT_END, self.RE_SIGNATURE
            )
            marks = self._find_marks(lines)

        territory_to_lines: Dict[str, List[str]] = {}
        for territory_slug, start, end in self._get_blocks(marks, len(lines)):
            territory_to_lines.setdefault(territory_slug, []).extend(lines[start:end])

        return {
            territory_slug: "\n".join(territory_lines)
            for territory_slug, territory_lines in territory_to_lines.items()
        }

    def build_segment(
        self, territory_slug: str, segment_text: str, gazette: Dict
    ) -> GazetteSegment:
        logging.debug(
            f'Creating segment for territory "{territory_slug}" from {gazette["file_path"]} file.'
        )
        territory_data = get_territory_data(territory_slug, self.territories)

        return GazetteSegment(
            **{
                **gazette,
                # segment specific values
                "processed": True,
                "file_checksum": get_checksum(segment_text),
                "source_text": segment_text.strip(),
                "territory_name": territory_data["territory_name"],
                "territory_id": territory_data["id"],
            }
        )

    def _get_blocks(
        self, marks: Iterator[Tuple[int, Optional[str]]], end: int
    ) -> Iterator[Tuple[str, int, int]]:
        """
        Yields (territory slug, first line, line after the last) for each stretch
        of the gazette that belongs to a single city
        """
        current: Optional[Tuple[str, int]] = None
        for index, territory_slug in marks:
            if current:
                yield (*current, index)
            current = (territory_slug, index) if territory_slug else None
        if current:
            yield (*current, end)

    def _is_old_layout(self, lines: List[str]) -> bool:
        filled = self._get_filled_lines(lines)
        return any(
            line == self.OLD_LAYOUT_SITE
            and self.RE_OLD_PAGE_NUMBER.fullmatch(following)
            for (_, line), (_, following) in zip(filled, filled[1:])
        )

    def _find_old_layout_marks(self, lines: List[str]) -> Iterator[Tuple[int, str]]:
        """
        Yields (line index, territory slug) where a city starts
        """
        filled = self._get_filled_lines(lines)
        slugs = self._get_slugs_by_name_key()

        for (_, previous), (index, line) in zip(filled, filled[1:]):
            territory_slug = slugs.get(self._get_name_key(line))
            if territory_slug and self.RE_OLD_PAGE_NUMBER.fullmatch(previous):
                yield index, territory_slug

    def _find_marks(self, lines: List[str]) -> Iterator[Tuple[int, Optional[str]]]:
        """
        Yields (line index, territory slug) where a city starts and
        (line index, None) where a section starts
        """
        filled = self._get_filled_lines(lines)
        slugs = self._get_slugs_by_name_key()
        sections = self.CITY_SECTIONS | self.OTHER_SECTIONS
        inside_cities = False

        for position, (index, line) in enumerate(filled):
            previous = filled[position - 1][1] if position else ""
            following = filled[position + 1][1] if position + 1 < len(filled) else ""
            if self.RE_PAGE_NUMBER.fullmatch(previous) and position > 1:
                # Número da página, se o que vem antes dele também for uma marca
                previous = filled[position - 2][1]

            territory_slug = slugs.get(self._get_name_key(line))

            if line in sections and self._is_boundary(previous):
                inside_cities = line in self.CITY_SECTIONS
                yield index, None
                continue

            if not (inside_cities and territory_slug):
                continue

            if self.RE_ACT_END.fullmatch(previous):
                is_title = True
            elif self._is_boundary(previous):
                is_title = self.RE_ACT_TYPE.fullmatch(following) is not None
            else:
                is_title = (
                    following in self.KNOWN_ACT_TYPES
                    and not self.RE_UNFINISHED_NAME.fullmatch(previous)
                )

            if is_title:
                yield index, territory_slug

    def _remove_pdf_bookmarks(
        self, lines: List[str], *last_line_patterns: re.Pattern
    ) -> List[str]:
        """
        O Tika põe os marcadores do PDF no fim do texto. Em algumas edições eles
        repetem o sumário, com os nomes das seções, dos municípios e dos tipos de
        ato, e seriam lidos como publicações sem conteúdo. Corta depois da última
        linha que só o diário escreve
        """
        for index in range(len(lines) - 1, -1, -1):
            line = lines[index].strip()
            if any(pattern.fullmatch(line) for pattern in last_line_patterns):
                return lines[: index + 1]
        return lines

    def _is_boundary(self, line: str) -> bool:
        return (
            not line
            or line in self.CITY_SECTIONS | self.OTHER_SECTIONS
            or line in {"Atos", "Licitações"}
            or self.RE_ACT_END.fullmatch(line) is not None
            or self.RE_SIGNATURE.fullmatch(line) is not None
            or self._is_page_header(line)
        )

    def _is_page_header(self, line: str) -> bool:
        """
        Em algumas páginas o cabeçalho sai repetido na mesma linha. Por isso tira
        as partes conhecidas e vê se sobra só o número da página
        """
        rest, parts = self.RE_PAGE_HEADER_PART.subn("", line)
        rest = rest.strip()
        return parts > 0 and (
            not rest or self.RE_PAGE_NUMBER.fullmatch(rest) is not None
        )

    def _get_filled_lines(self, lines: List[str]) -> List[Tuple[int, str]]:
        return [(i, line.strip()) for i, line in enumerate(lines) if line.strip()]

    def _get_slugs_by_name_key(self) -> Dict[str, str]:
        return {
            self._get_name_key(territory["territory_name"]): get_territory_slug(
                territory["territory_name"], self.STATE_CODE
            )
            for territory in self.territories
            if territory["state_code"] == self.STATE_CODE
            and not territory["id"].endswith("00000")
        }

    def _get_name_key(self, name: str) -> str:
        """
        Ignora acentos e espaços, que variam no diário ("São Josédo Calçado"), e
        mantém as maiúsculas, que distinguem o título de "MUNICÍPIO DE SERRA"
        """
        without_accents = unicodedata.normalize("NFKD", name)
        return re.sub(r"[\s\u0300-\u036f]", "", without_accents)
