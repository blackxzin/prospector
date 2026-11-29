# Prospector: instruções para o Claude

Sistema de prospecção local: Google Maps → SQLite → WhatsApp (WA-AKG), com fila de aprovação, respostas, follow-ups, painel e CLI (`.venv/bin/prospector`).

## Skills de negócio (The Minimalist Entrepreneur): use sempre

As skills ficam em `~/.claude/skills` (repositório slavingia/skills). Quando estiver rodando ou mexendo no projeto, carregue a skill certa com a ferramenta Skill **antes** de agir:

| Quando | Skill |
|---|---|
| "br rodar" / rotina diária: montar a fila, escolher nichos, revisar as respostas do dia e o que aprender com cada recusa | `first-customers` |
| Rascunhar resposta para um lead que respondeu, follow-up manual ou mudança nos templates de mensagem (`templates*.yaml`) | `first-customers` |
| Proposta, orçamento, mensalidade, pacotes (`prospector proposta`, `financeiro.yaml`) ou o lead pergunta preço | `pricing` |
| Prompt de site de exemplo, demo grátis ou exemplo de bot para um lead interessado | `processize` |
| Decidir gasto, ferramenta paga, novo canal, contratar ou mudança grande de estratégia | `minimalist-review` (e `grow-sustainably` se envolver dinheiro ou contratação) |
| Testar nicho novo ou serviço novo (ex.: nicho `tatuagem`) | `validate-idea` |
| Conteúdo para o Instagram @novatech_devs ou plano de divulgação | `marketing-plan` |

Regras ao usar:
- A skill orienta o **raciocínio**. Ela não muda as regras abaixo, que vêm do usuário.
- Na rotina diária, depois do envio, feche com 1 a 3 aprendizados curtos do dia, no espírito do `first-customers`: o que funcionou, quem recusou e por quê, e o que ajustar no texto ou no nicho.

## Regras fixas do usuário

- **Nunca** mandar mensagem no WhatsApp sem o usuário aprovar o texto exato. Itens da fila gerados pelos templates entram quando o usuário pede "br rodar".
- Link do portfólio: `https://portifolio-dupla.vercel.app` (com "i"). Leia sempre do `templates.yaml`, nunca digite de cabeça.
- Limite: `MAX_POR_DIA=30` no `.env` (teto do código). Janelas: seg a sex, 09:00–11:30 e 14:00–17:30.
- Preferência atual da rotina: **só clientes novos (sem follow-up)**, nichos clínicas, academias (inclui lutas) e tatuagem, priorizando `sem_site`/`so_social`. Confirme com o usuário se ele pedir outra coisa.
- Prompts de site seguem o formato dos `data/prompt-*.md`, com 3D em 3 níveis que funciona no celular e no modo economia, só dados reais e campos para preencher.
- Commits sem nenhuma linha de atribuição.

## Rotina "br rodar" (resumo)

1. `prospector status`, `systemctl --user is-active prospector-enviar prospector-respostas prospector-painel` e sessão do WA-AKG (`WaClient.session_ok()`).
   - Se estiver parado por queda do WA-AKG: `prospector retomar`, voltar `erro` para `novo`/`aprovado` e reiniciar o `prospector-enviar`.
   - Se a sessão estiver `LOGGED_OUT`: reconectar por QR (`POST /api/sessions/prospector/start` + `GET /qr`).
2. Montar a fila: leads `tem_site`/`site_problema` em `novo_tmp`, depois `prospector fila --nicho X --tamanho N` por nicho, depois voltar `novo_tmp` para `novo`. Cancelar follow-ups se o usuário pediu só novos.
3. `prospector aprovar --todos` e reiniciar o `prospector-enviar`.
4. Revisar as respostas desde o último dia (separar robô de gente) e fechar com os aprendizados (skill `first-customers`).
