"""Monta o JSON de um site de exemplo (repositório exemplos-novatech) a partir de um lead do banco.

O JSON só leva dados reais que o Maps trouxe (nome, endereço, WhatsApp, nota, avaliações, horário).
Logo, fotos e cores do Instagram entram depois, à mão, em leads/<slug>/ e no próprio JSON.
"""
from __future__ import annotations

import json
import re
import sqlite3
import unicodedata
from pathlib import Path
from typing import Any

# nicho do prospector -> modelo em exemplos-novatech/modelos/
MODELOS = {
    "tatuagem": "tatuagem",
    "corretores": "imobiliaria",
    "academias": "academia",
    "veiculos": "veiculos",
    "clinicas": "clinica",
    "saloes": "barbearia",
}

REVIEW_MIN, REVIEW_MAX, REVIEW_CORTE, REVIEWS_QTD = 30, 600, 240, 5


def slugify(nome: str) -> str:
    base = nome.split(" | ")[0].split(" - ")[0]
    sem_acento = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")
    return slug[:60].strip("-") or "lead"


def limpar_nome(nome: str) -> str:
    """Tira emoji e o que vem depois de ' | ' ou ' - ' (ex.: 'Studio Ficticio - Tatuagens')."""
    base = nome.split(" | ")[0].split(" - ")[0]
    base = "".join(ch for ch in base if unicodedata.category(ch)[0] in "LNPZ" or ch in "&'")
    return re.sub(r"\s+", " ", base).strip(" -•")


def parse_endereco(endereco: str | None, nome: str) -> dict[str, str]:
    """'Nome - R. X, 258 - Piraju, SP, 18000-000' -> rua, uf, cep."""
    texto = (endereco or "").strip()
    if texto.startswith(nome):
        texto = texto[len(nome):].lstrip(" -")
    cep = re.search(r"\b(\d{5}-\d{3})\b", texto)
    uf = re.search(r",\s*([A-Z]{2})\b", texto)
    rua = texto.split(" - ")[0].strip() if " - " in texto else texto.split(",")[0].strip()
    return {"rua": rua, "uf": uf.group(1) if uf else "SP", "cep": cep.group(1) if cep else ""}


def escolher_reviews(avaliacoes_json: str | None) -> list[dict[str, str]]:
    try:
        itens = json.loads(avaliacoes_json or "[]")
    except json.JSONDecodeError:
        return []
    bons = []
    for it in itens if isinstance(itens, list) else []:
        texto = re.sub(r"\s+", " ", str(it.get("texto") or "")).strip()
        if it.get("nota") != 5 or not (REVIEW_MIN <= len(texto) <= REVIEW_MAX):
            continue
        if len(texto) > REVIEW_CORTE:
            texto = texto[:REVIEW_CORTE].rsplit(" ", 1)[0].rstrip(",.;") + "…"
        nome = " ".join(p.capitalize() if p.islower() else p for p in str(it.get("nome") or "").split())
        bons.append({"nome": nome or "Cliente", "texto": texto})
    return bons[:REVIEWS_QTD]


def montar(lead: sqlite3.Row | dict[str, Any], portfolio: str, modelo: str | None = None) -> dict[str, Any]:
    lead = dict(lead)
    modelo = modelo or MODELOS.get(lead.get("nicho") or "")
    if not modelo:
        raise ValueError(f"Sem modelo para o nicho {lead.get('nicho')!r}. Use --modelo ({', '.join(sorted(set(MODELOS.values())))}).")
    if not lead.get("telefone") or lead.get("latitude") is None:
        raise ValueError("Lead sem telefone ou sem coordenadas do Maps.")
    nome = limpar_nome(lead["nome"])
    end = parse_endereco(lead.get("endereco"), lead["nome"])
    try:
        horarios = json.loads(lead.get("horarios_json") or "null")
    except json.JSONDecodeError:
        horarios = None
    return {
        "modelo": modelo,
        "slug": slugify(nome),
        "lead_id": lead["id"],
        "nome": nome,
        "cidade": lead.get("cidade") or "",
        "uf": end["uf"],
        "rua": end["rua"],
        "cep": end["cep"],
        "lat": lead["latitude"],
        "lng": lead["longitude"],
        "maps_url": (lead.get("maps_link") or "").split("/data=")[0] or None,
        "whatsapp": str(lead["telefone"]),
        "nota": lead.get("nota"),
        "avaliacoes": lead.get("avaliacoes"),
        "horarios": horarios if isinstance(horarios, dict) else None,
        "reviews": escolher_reviews(lead.get("avaliacoes_json")),
        "instagram": None,
        "portfolio_url": portfolio,
    }


def gravar(dados: dict[str, Any], exemplos_dir: Path, forcar: bool = False) -> Path:
    destino = exemplos_dir / "leads" / f"{dados['slug']}.json"
    if destino.exists() and not forcar:
        raise FileExistsError(f"{destino} já existe (pode ter edição manual). Use --forcar para sobrescrever.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return destino
