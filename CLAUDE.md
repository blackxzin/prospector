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
- Preferência atual da rotina: **só clientes novos (sem follow-up)**, priorizando `sem_site`/`so_social` e cidades da região (interior de SP/norte do PR). Desde 2026-12-01 os nichos são os em que o dono responde o próprio WhatsApp: corretores, advogados, mecânicos, tatuagem e os novos `planejados` (marmoraria, vidraçaria, marcenaria) e `solar`. Clínicas caíram (4,5% de interesse, quase sempre robô ou recepção). Rode `prospector nichos` para rever. Confirme com o usuário se ele pedir outra coisa.
- Prompts de site seguem o formato dos `data/prompt-*.md`, com 3D em 3 níveis que funciona no celular e no modo economia, só dados reais e campos para preencher.
- Commits sem nenhuma linha de atribuição.

## Rotina "br rodar" (resumo)

1. `prospector status`, `systemctl --user is-active prospector-enviar prospector-respostas prospector-painel` e sessão do WA-AKG (`WaClient.session_ok()`).
   - Se estiver parado por queda do WA-AKG: `prospector retomar`, voltar `erro` para `novo`/`aprovado` e reiniciar o `prospector-enviar`.
   - Se a sessão estiver `LOGGED_OUT`: reconectar por QR (`POST /api/sessions/prospector/start` + `GET /qr`).
2. Montar a fila: leads `tem_site`/`site_problema` (e de nichos fora do plano) em `novo_tmp`, e leads `enviado` em `enviado_tmp` (senão o `fila` enche de follow-up), depois `prospector fila --nicho X --tamanho N` por nicho (N = total aberto na fila), depois voltar os `_tmp`. Revisar a lista e cancelar o que estiver fora da região ou do nicho (ex.: corretora de seguros, revenda de carro em mecânicos).
3. `prospector aprovar --todos` e reiniciar o `prospector-enviar`.
4. Revisar as respostas desde o último dia (separar robô de gente) e fechar com os aprendizados (skill `first-customers`).

## Site de exemplo para lead interessado

Modelos prontos em `~/workproject/exemplos-novatech/modelos/`, feitos a partir dos sites do Lucas: `tatuagem` (pegada gótica, caveiras), `imobiliaria` (Casa Áurea), `academia`, `veiculos`, `clinica`, `barbearia`. O nicho→modelo fica em `MODELOS` de `prospector/exemplo.py`.

1. `prospector exemplo <lead_id>` grava `leads/<slug>.json` com dados do Maps (nome, endereço, WhatsApp, nota, avaliações reais, horário).
2. Instagram do lead (regra do usuário): logo, @ e fotos reais em `leads/<slug>/` e no JSON. Logo vira a peça interativa; cores do logo.
3. `node scripts/build.mjs <slug>` e conferir no celular, inclusive sem WebGL / modo bateria (tem que animar, nunca ficar parado nem quebrar).
4. Publicar e mandar o link com pergunta simples + prazo ("Se curtir, troco pelas fotos de vocês e deixo no ar essa semana. O que achou?"), texto aprovado pelo usuário.
