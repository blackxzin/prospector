import json

import pytest

from prospector import exemplo


def lead(**kw):
    base = {
        "id": 1, "nome": "Estúdio Fulano Teste", "nicho": "tatuagem", "cidade": "Piraju",
        "endereco": "Estúdio Fulano Teste - R. das Flores, 100 - Piraju, SP, 18000-000",
        "telefone": "5514999990000", "latitude": -23.2, "longitude": -49.3, "nota": 4.8, "avaliacoes": 38,
        "maps_link": "https://www.google.com/maps/place/X/data=!4m7?authuser=0",
        "horarios_json": json.dumps({"domingo": ["Fechado"]}),
        "avaliacoes_json": json.dumps([
            {"nome": "ana paula", "nota": 5, "texto": "Mão super leve e resultados perfeitos, recomendo demais"},
            {"nome": "Ruim", "nota": 2, "texto": "Não gostei do atendimento que tive no estúdio"},
            {"nome": "Curta", "nota": 5, "texto": "Top"},
        ]),
    }
    return {**base, **kw}


def test_slugify_tira_acento_e_sufixo():
    assert exemplo.slugify("Estúdio Fulano Teste") == "estudio-fulano-teste"
    assert exemplo.slugify("Joao Exemplo | Corretor") == "joao-exemplo"


def test_limpar_nome_remove_emoji_e_sufixo():
    assert exemplo.limpar_nome("🏠 Pedro Modelo | Corretor de Imóveis") == "Pedro Modelo"
    assert exemplo.limpar_nome("Studio Ficticio - Tatuagens") == "Studio Ficticio"


def test_parse_endereco():
    end = exemplo.parse_endereco(lead()["endereco"], "Estúdio Fulano Teste")
    assert end == {"rua": "R. das Flores, 100", "uf": "SP", "cep": "18000-000"}


def test_escolher_reviews_so_cinco_estrelas_e_tamanho_ok():
    r = exemplo.escolher_reviews(lead()["avaliacoes_json"])
    assert [x["nome"] for x in r] == ["Ana Paula"]


def test_escolher_reviews_json_quebrado():
    assert exemplo.escolher_reviews("{quebrado") == []


def test_montar_tatuagem():
    d = exemplo.montar(lead(), "https://portfolio.example")
    assert d["modelo"] == "tatuagem"
    assert d["slug"] == "estudio-fulano-teste"
    assert d["maps_url"] == "https://www.google.com/maps/place/X"
    assert d["whatsapp"] == "5514999990000"


def test_montar_sem_modelo_para_nicho():
    with pytest.raises(ValueError):
        exemplo.montar(lead(nicho="advogados"), "")


def test_montar_corretor_vai_para_imobiliaria():
    assert exemplo.montar(lead(nicho="corretores"), "")["modelo"] == "imobiliaria"


def test_gravar_nao_sobrescreve(tmp_path):
    d = exemplo.montar(lead(), "")
    exemplo.gravar(d, tmp_path)
    with pytest.raises(FileExistsError):
        exemplo.gravar(d, tmp_path)
    exemplo.gravar(d, tmp_path, forcar=True)
    assert json.loads((tmp_path / "leads" / "estudio-fulano-teste.json").read_text())["lead_id"] == 1
