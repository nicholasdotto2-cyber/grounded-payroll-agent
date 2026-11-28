# grounded-payroll-agent

Chatbot su paghe e lavoro in Italia, con fonti ufficiali datate e una knowledge base con versioni. Non è consulenza legale.

Il "maintainer" è l'autore del repository (vedi `LICENSE`).

## Obiettivo e velocità

- Il perimetro è in `intent/chatbot-normativo/` (intent, spec, plan). Ciò che è fuori perimetro va nella sezione "Dopo" di `plan.md`: non si costruisce.
- Tempo massimo: 2 giorni lavorativi. Prima una tappa che funziona da capo a fondo (domanda, risposta con fonte, test verde), poi il resto.
- Prima di usare una libreria nel codice, provala con uno script minimo (Windows, Python 3.12 con uv, D1 di `plan.md`).
- Quando hai abbastanza informazioni per agire, agisci. Niente astrazioni senza un secondo uso reale.

## Come si lavora (Claude Code e playbook AI-native SDLC)

- Ogni modifica: `intent.md`, poi `spec.md`, poi plan mode e `plan.md`, poi codice. Dopo ogni file, serve l'ok del maintainer. Niente codice prima di un `plan.md` accettato.
- Se il lavoro si discosta da `plan.md`, aggiorna `plan.md` nello stesso passaggio.
- Ogni passo del piano finisce con un comando che dà pass o fail.
- Tra un passo del piano e il successivo: `/clear` o una sessione nuova che riparte da `plan.md`.

## Subagenti (`.claude/agents/`)

- `doc-researcher`: prima di scrivere codice che integra LangChain, SDK MCP, Qdrant, fastembed o API Anthropic. Legge la doc ufficiale della versione installata, così il contesto resta pulito.
- `source-checker`: dopo ogni modifica a test, valutazione o README. Ogni cifra deve essere nella fonte citata.
- `verifier`: prima di dire "fatto". Poi mostra l'output reale dei comandi.
- `reviewer`: dopo il `verifier`, prima di ogni pull request verso `main`.
- Un errore che Claude ripete due volte diventa una regola qui, o un hook in `.claude/settings.json`.

## Comandi

- `uv sync`: crea `.venv` con Python 3.12 e installa le dipendenze di `uv.lock`.
- `uv run pytest -m "not retrieval and not live"`: test unitari, senza rete e senza chiavi.
- `uv run pytest -m retrieval`: test che usano il modello di embedding (al primo avvio lo scarica in `.cache/fastembed`, circa 1 GB).
- `uv run pytest -m live`: test con l'API Anthropic (serve `ANTHROPIC_API_KEY` in `.env`).
- `uv run grounded-payroll-agent ingest`: prepara la knowledge base dai testi del repository.
- `uv run grounded-payroll-agent chat "domanda"`: una domanda; senza argomento apre una sessione interattiva; `--data AAAA-MM-GG` per una data.
- `uv run grounded-payroll-agent changes`: confronta le fonti con l'ultima versione.
- `uv run grounded-payroll-agent eval --model <modello>`: valutazione, spende (tetto in `PAYROLL_EVAL_BUDGET_USD`).

## Regole del dominio

- Ogni cifra in una risposta, in un test o nel README deve esistere nella fonte citata o nell'output di uno strumento del codice. Un numero sbagliato è il difetto più grave di questo repository.
- Solo fonti ripubblicabili: Normattiva e circolari di INPS, Agenzia delle Entrate, INAIL. Nessun testo di CCNL.
- Nessun dato reale di persone o aziende. L'azienda demo è inventata. Nessun nome o marchio di prodotti HR esistenti.
- I valori attesi nei test vengono dalla fonte, letti e citati. Mai da memoria.

## Git e GitHub

- Un branch per ogni modifica (`feat/<data>-<nome-della-cartella-intent>`, per esempio `feat/2026-11-26-chatbot-normativo` per `intent/chatbot-normativo/`), una pull request verso `main`, merge di tipo squash solo con CI verde e review secondo `REVIEW.md`.
- Commit piccoli, uno per passo del piano. Su `main` pubblico la prima storia è riorganizzata in commit logici, uno per area, con il contenuto finale. Messaggio in inglese, all'imperativo, con prefisso: `feat:`, `fix:`, `test:`, `docs:`, `chore:`.
- Mai nel repository: `.env`, chiavi, dati reali, testi di CCNL, l'indice Qdrant (`.qdrant/`). Le variabili necessarie vanno in `.env.example`, senza valori.
- CI in `.github/workflows/ci.yml`: pytest senza chiavi API, Python 3.12 con `astral-sh/setup-uv` e la sua cache, azioni fissate allo SHA del commit (raccomandazione di GitHub).
- Dipendenze: `.github/dependabot.yml` per `uv` e `github-actions`, cadenza settimanale.
- `git push`, creazione del repository e impostazioni di GitHub: solo il maintainer, o con il suo ok.

### Checklist di pubblicazione

1. `git config user.name` e `git config user.email` con l'indirizzo noreply di GitHub (`ID+USERNAME@users.noreply.github.com`).
2. Controllo dei segreti in tutta la storia: `git log -p --all | grep -inE "sk-ant-|api[_-]?key|token"`. Deve restituire solo righe senza valori.
3. File del profilo community: `README.md` (prima riga: non è consulenza legale), `LICENSE`, `SECURITY.md`.
4. Su GitHub, nelle impostazioni del repository: Dependabot alerts, private vulnerability reporting, protezione di `main` (niente force push, CI obbligatoria). Secret scanning e push protection per l'utente sono già attivi sui repository pubblici.
