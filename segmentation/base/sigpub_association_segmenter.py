import logging
import re
from typing import Any, ClassVar, Dict, List, Tuple

from tasks.utils.territories import (
    get_territory_data,
    get_territory_slug,
    get_territory_slug_to_data_map,
)
from tasks.utils.text import get_checksum

from .association_segmenter import AssociationSegmenter
from .gazette_segment import GazetteSegment


class SigpubAssociationSegmenter(AssociationSegmenter):
    """Base segmenter for SIGPUB municipal-association gazettes."""

    STATE_CODE: ClassVar[str]
    STATE_HEADER: ClassVar[str]
    TERRITORY_NAME_FIXES: ClassVar[Dict[str, str]] = {}

    RE_MUNICIPALITY_HEADER_PREFIX = re.compile(
        r"^(?:"
        r"PREFEITURA\s+(?:MUNICIPAL|MUNIIPAL)\s+(?:D[EAO]\s+)?"
        r"|PREFEITURA\s+DO\s+MUNIC[ÍI]PIO\s+D[EAO]\s+"
        r"|PREFEITURA\s+D[EAO]\s+"
        r"|MUNIC[ÍI]PIO\s+D[EAO]\s+"
        r")",
        re.IGNORECASE,
    )
    RE_DANGLING_PREPOSITION = re.compile(
        r"(?:\b(?:DE|DA|DO|DAS|DOS)|\bD['´`])\s*$",
        re.IGNORECASE,
    )
    RE_PAGE_FOOTER_URL = re.compile(
        r"(?:\n|^)[^\S\n]*(?:https?://)?www\.diariomunicipal\.com\.br/[a-z0-9-]+\s+\d+[^\S\n]*(?=\n|$)"
    )
    RE_CODIGO_IDENTIFICADOR_LINE = re.compile(
        r"^[^\S\n]*Código\s+Ide ?ntificador:\s*\w+[^\S\n]*$",
        re.MULTILINE,
    )
    RE_CODIGO_IDENTIFICADOR = re.compile(r"Código\s+Ide ?ntificador:\s*\w+")
    RE_LETTERS = re.compile(r"[A-Za-zÀ-ÿ]{2,}")

    def get_gazette_segments(self, gazette: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Return a list of segment metadata dicts for each municipality found."""
        territory_to_text_map = self.split_text_by_territory(gazette["source_text"])
        return [
            self.build_segment(territory_slug, segment_text, gazette).__dict__
            for territory_slug, segment_text in territory_to_text_map.items()
        ]

    def split_text_by_territory(self, text: str) -> Dict[str, str]:
        """Segment an aggregated SIGPUB gazette text by municipality slug."""
        if not text or not text.strip():
            return {}

        edition_header = self._extract_edition_header(text)
        clean_text = self._clean_gazette_text(text, edition_header)
        section_bounds = self._find_section_bounds(clean_text)
        if not section_bounds:
            return {}

        slug_to_data = get_territory_slug_to_data_map(self.territories)
        territory_to_text_map: Dict[str, str] = {}

        for idx, (section_start, body_start) in enumerate(section_bounds):
            section_end = (
                section_bounds[idx + 1][0]
                if idx + 1 < len(section_bounds)
                else len(clean_text)
            )
            after_state = clean_text[body_start:section_end]
            header_lines = [
                line.strip() for line in after_state.splitlines() if line.strip()
            ][:3]
            if not header_lines or not self._is_municipality_header(header_lines[0]):
                continue

            territory_slug = self._resolve_territory_slug(header_lines, slug_to_data)
            section_text = clean_text[section_start:section_end].strip()

            if territory_slug not in territory_to_text_map:
                territory_to_text_map[territory_slug] = (
                    f"{edition_header}\n\n{section_text}"
                    if edition_header
                    else section_text
                )
            else:
                territory_to_text_map[territory_slug] = (
                    f"{territory_to_text_map[territory_slug]}\n\n{section_text}"
                )

        return territory_to_text_map

    def build_segment(
        self, territory_slug: str, segment_text: str, gazette: Dict[str, Any]
    ) -> GazetteSegment:
        """Build a GazetteSegment for a segmented municipality."""
        logging.debug(
            f'Creating segment for territory "{territory_slug}" from {gazette["file_path"]} file.'
        )
        territory_data = get_territory_data(territory_slug, self.territories)
        clean_segment_text = segment_text.strip()

        return GazetteSegment(
            **{
                **gazette,
                # segment specific values
                "processed": True,
                "file_checksum": get_checksum(clean_segment_text),
                "source_text": clean_segment_text,
                "territory_name": territory_data["territory_name"],
                "territory_id": territory_data["id"],
            }
        )

    def _extract_edition_header(self, text: str) -> str:
        first_line = text.lstrip().split("\n", maxsplit=1)[0].rstrip()
        if (
            first_line
            and first_line.upper() != self.STATE_HEADER.upper()
            and not first_line.upper().startswith("EXPEDIENTE")
        ):
            return first_line
        return ""

    def _clean_gazette_text(self, text: str, edition_header: str) -> str:
        clean_text = text
        if edition_header:
            clean_text = re.sub(
                rf"(?:\n|^)[^\S\n]*{re.escape(edition_header)}[^\S\n]*(?=\n|$)",
                "",
                clean_text,
            )
        clean_text = self.RE_PAGE_FOOTER_URL.sub("", clean_text)

        cod_matches = list(self.RE_CODIGO_IDENTIFICADOR_LINE.finditer(clean_text))
        if not cod_matches:
            cod_matches = list(self.RE_CODIGO_IDENTIFICADOR.finditer(clean_text))
        if cod_matches:
            clean_text = clean_text[: cod_matches[-1].end()]
        return clean_text

    def _find_section_bounds(self, clean_text: str) -> List[Tuple[int, int]]:
        state_header_pattern = re.compile(
            rf"(?:^|\n)([^\S\n]*{re.escape(self.STATE_HEADER)}[^\S\n]*\n+)",
            re.MULTILINE,
        )
        section_bounds: List[Tuple[int, int]] = []

        for match in state_header_pattern.finditer(clean_text):
            start = match.start(1)
            body_start = match.end()
            if not section_bounds:
                prefix = clean_text[:start]
                if not self.RE_CODIGO_IDENTIFICADOR.search(prefix):
                    section_bounds.append((start, body_start))
                continue

            prev_body_start = section_bounds[-1][1]
            chunk_before = clean_text[prev_body_start:start]
            last_cod = None
            for cod_match in self.RE_CODIGO_IDENTIFICADOR_LINE.finditer(chunk_before):
                last_cod = cod_match
            if last_cod is None:
                for cod_match in self.RE_CODIGO_IDENTIFICADOR.finditer(chunk_before):
                    last_cod = cod_match
            if last_cod is None:
                continue

            gap_after_cod = chunk_before[last_cod.end() :]
            if not self.RE_LETTERS.search(gap_after_cod):
                section_bounds.append((start, body_start))

        return section_bounds

    def _is_municipality_header(self, line: str) -> bool:
        return bool(self.RE_MUNICIPALITY_HEADER_PREFIX.match(line))

    def _resolve_territory_slug(
        self, header_lines: List[str], slug_to_data: Dict[str, Dict[str, Any]]
    ) -> str:
        candidates: List[str] = []
        if len(header_lines) >= 3:
            candidates.append(" ".join(header_lines[:3]))
        if len(header_lines) >= 2:
            candidates.append(" ".join(header_lines[:2]))
        if not self.RE_DANGLING_PREPOSITION.search(header_lines[0]):
            candidates.append(header_lines[0])

        if slug_to_data:
            for candidate in candidates:
                clean_name = self._normalize_territory_name(candidate)
                slug = get_territory_slug(clean_name, self.STATE_CODE)
                if slug in slug_to_data:
                    return slug

        fallback_source = (
            " ".join(header_lines[:2])
            if len(header_lines) >= 2
            and self.RE_DANGLING_PREPOSITION.search(header_lines[0])
            else header_lines[0]
        )
        return get_territory_slug(
            self._normalize_territory_name(fallback_source), self.STATE_CODE
        )

    def _normalize_territory_name(self, territory_name: str) -> str:
        clean_name = re.sub(r"\s+", " ", territory_name).strip()
        clean_name = self.RE_MUNICIPALITY_HEADER_PREFIX.sub(
            "", clean_name, count=1
        ).strip()
        clean_name = re.sub(
            rf"\s*[-/]\s*{re.escape(self.STATE_CODE)}\s*$",
            "",
            clean_name,
            flags=re.IGNORECASE,
        ).strip()
        return self.TERRITORY_NAME_FIXES.get(clean_name.upper(), clean_name)
