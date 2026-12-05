from segmentation.base import SigpubAssociationSegmenter


class MGAssociacaoMunicipiosSegmenter(SigpubAssociationSegmenter):
    STATE_CODE = "MG"
    STATE_HEADER = "ESTADO DE MINAS GERAIS"
    TERRITORY_NAME_FIXES = {
        "SÃO THOMÉ DAS LETRAS": "SÃO TOMÉ DAS LETRAS",
    }
