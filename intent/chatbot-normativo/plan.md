# Plan: chatbot normativo su paghe e lavoro (from intent.md and spec.md)
Status: accepted (26/11/2026). Decisioni D1-D8 incluse nel piano.

## Context
Repository pubblico `grounded-payroll-agent`, da costruire in al massimo 2 giorni lavorativi (intent e spec accettati il 26/11/2026). All'inizio il repository aveva solo `CLAUDE.md`, `REVIEW.md`, `.gitignore`, `.gitattributes`, `.claude/` (settings e 4 subagenti) e `intent/`. Questo piano dice quali file nascono, in che ordine, e come si prova ogni passo. Requisiti R1-R25 e aree di rischio 1-9: `intent/chatbot-normativo/spec.md`. Il piano ha passato la "prova dell'estraneo" del playbook: un revisore a contesto pulito ha trovato 8 punti, tutti chiusi qui sotto.

## Decisioni di piano (D1-D8)
| # | Decisione | Scelta |
|---|---|---|
| D1 | Versione di Python | 3.12 con uv, in locale e in CI. Tutte le librerie hanno wheel per 3.14, ma `langgraph` non dichiara 3.14, e una versione sola evita differenze tra PC e CI. uv installa CPython 3.12 se manca (`.python-version`). (spec concern 1) |
| D2 | Azienda finta | 5 dipendenti inventati. Campi: `id`, `nome`, `data_assunzione`, `tempo` (pieno o parziale), `giorni_settimana` (5 o 6). Azienda: nome inventato, codice del contratto "Terziario". `get_employee` restituisce il minimo di legge "4 settimane" (art. 10 D.Lgs. 66/2003) e la nota "il contratto collettivo può prevedere di più". Niente conversione in giorni e niente pro rata: sono interpretazioni, il README lo dice nei limiti. |
| D3 | Cosa salta il controllo dei numeri (R14) | Date (`1/1/2027`, `2027-01-01`, `1 gennaio 2027`, GG-MM-AAAA come `01-01-2025`, GG.MM.AAAA come `28.06.2026`, GG/MM senza anno), anni da soli, riferimenti di legge (`art. 10`, `comma 9`, `c. 9`, `n. 6/2026`, `D.Lgs. 81/2015`). Gli ordinali (`4°`) si controllano: valgono anche se la fonte usa la parola (`quarto`). |
| D4 | Domanda che non si conferma nella fonte | Esce dalla valutazione. Soglie con N domande: corrette almeno N-2; con fonte o rifiuto motivato N su N; 0 cifre senza riscontro. |
| D5 | Giudice LLM | Non serve: ogni domanda ha un tipo di controllo che il codice applica (vedi passo 5). Risparmia tempo e costo. |
| D6 | Giri di valutazione | Tetto finale di 13 giri completi, scritti nel report, e tetto di spesa di 5 dollari per tutti i giri. La storia dei giri è in "Scostamenti durante la costruzione". |
| D7 | Download delle fonti | Massimo 1 ora e mezza per il passo 2. Il download automatico si fa per i PDF INPS e per Normattiva (export Akoma Ntoso). Se una fonte non si scarica in tempo, si salva a mano dalla pagina ufficiale e l'ingestion registra l'hash. (spec concern 2) |
| D8 | Prezzi per il costo nel report | Tabella in `src/grounded_payroll_agent/config.py`, con data e fonte: Opus 5.5 4 dollari per milione di token in ingresso, 20 in uscita, 0,20 per la lettura dalla cache, 5 per la scrittura in cache da 5 minuti (https://platform.claude.com/docs/en/about-claude/pricing, letta il 26/11/2026, data `PRICES_DATE`). Gli stessi campi valgono per Haiku 5.5 e Sonnet 5.5. |

## Scelte tecniche (doc lette il 26/11/2026)
- **Dipendenze:** `langchain` 1.5, `langchain-anthropic` 1.7, `langchain[mcp]` (adattatore MCP di LangChain, beta, usa il client di `fastmcp` 4), `mcp` 2.3 (SDK ufficiale: in v2 la classe è `MCPServer`, `FastMCP` non esiste più), `qdrant-client[fastembed]` 1.20, `pyyaml`, `pypdf`, `beautifulsoup4`, `httpx`, `tenacity`. Dev: `pytest`, `ruff`. Scartato `langchain-mcp-adapters`: non più mantenuto, richiede `mcp<2`.
- **Modello:** il default è `config.MODEL` (`claude-haiku-5-5`), scelto con il confronto dei tre modelli (D6, Decisione 10). `ChatAnthropic(model=MODEL, max_retries=2, timeout=60)`: 2 nuovi tentativi, quindi 3 in tutto (R10). Su Opus 5.5 il thinking non si spegne, si regola `effort`.
- **Agente:** `from langchain.agents import create_agent`, con `response_format` per lo schema della risposta.
- **Schema della risposta:** `answer`, `sources[]` (id della fonte, articolo o paragrafo, URL), `valid_on`, `refused`, `refusal_reason`, `conflicts[]`. La frase "Da validare con il consulente del lavoro." la aggiunge il codice, non il modello.
- **Embedding:** fastembed `sentence-transformers/paraphrase-multilingual-mpnet-base-v2` (768 dim, 1 GB, 512 token, senza prefissi). Fisso: si regolano solo la dimensione delle parti e k.
- **Qdrant locale:** `QdrantClient(path=...)`, percorso da `PAYROLL_QDRANT_PATH` (default `.qdrant`). Un solo processo alla volta apre la cartella: i test costruiscono indici propri in `tmp_path`.
- **Filtro per data:** date come interi `AAAAMMGG`, `valid_to` assente = `99991231`, filtro con `models.Range`.
- **Parametri con più valori:** `kb/parametri.yaml` può avere più righe con lo stesso nome. `get_parameter` restituisce tutte le righe valide alla data, con `conflict: true` se sono 2 o più. Così la trappola IRPEF si vede.
- **Corpus: 10 fonti.** Le 9 della spec più la norma che abroga il TUIR come fonte a sé, valida dal 1/1/2027. Così alla data del 2027 la ricerca trova l'abrogazione anche se il TUIR è filtrato.
- **Errori simulati:** `PAYROLL_FAKE_FAULTS="429:0.2,500:0.1,slow:0.1"` e `PAYROLL_FAKE_SEED` per i test ripetibili.
- **Fonti:** Normattiva in formato Akoma Ntoso (XML con gli articoli già separati). Licenza Normattiva CC BY 4.0 dal 1/1/2026: attribuzione nel README. INPS: il PDF ufficiale. Agenzia delle Entrate: HTML.
- **CI e dipendenze:** `astral-sh/setup-uv` con cache al posto di `cache: 'pip'`; Dependabot con l'ecosistema `uv` (lo conferma `doc-researcher` al passo 11; se non c'è, `pip`). Azioni fissate allo SHA.

## Modifiche alla spec e a CLAUDE.md
Dopo l'accettazione del piano, `spec.md` e `CLAUDE.md` sono stati allineati a D3, D4, D5 e a uv nel commit iniziale.

## Scostamenti durante la costruzione
- 26/11, passo 1: l'export Akoma Ntoso di Normattiva non risponde con XML alle chiamate dirette. Le fonti Normattiva si scaricano come HTML dall'URN del singolo articolo (`~artN`). Le parti restano per articolo.
- 26/11, passo 1: la verifica delle fonti dice che il comma 9 della L. 199/2025 è abrogato dal D.Lgs. 117/2026 dal 1/1/2027 (art. 376 e art. 377). La fonte 7 ha quindi `valid_to` 31/12/2026, e la domanda sui premi 2026-2027 si fa a una data del 2026.
- 26/11, passo 3: `conflict` è vero quando le righe valide hanno valori diversi, non solo quando sono 2 o più. La scheda dell'Agenzia delle Entrate ha due righe per la seconda aliquota IRPEF (35 e 33): con la regola "2 o più righe" anche due righe con lo stesso valore darebbero un conflitto falso.
- 26/11, passo 8: in più `tests/test_agent.py`, senza API: frase finale, rifiuto per cifre senza riscontro (R14) e calcolo del costo.
- 26/11, passo 8: `get_parameter` e `get_employee` restituiscono anche `url` (dell'articolo citato, altrimenti della fonte, da `fonti.yaml`). Senza, il modello non poteva copiare l'URL in `sources` e il test live falliva su `url.startswith("https://")`.
- 26/11, passo 6: la sola ricerca per significato dava 10 domande su 13 (N09, T01, T02 fuori dai primi 5) e regolare dimensione delle parti (600, 900, 1200, 1800) e k non bastava: T02 entrava solo con k=22. `store.search` ora è ibrida: ricerca per significato e per parole esatte (BM25 con vettori sparsi di Qdrant, IDF calcolato da Qdrant), fuse con RRF, e al massimo 2 parti per fonte nei risultati (MAX_PER_SOURCE), perché la scheda IRPEF dell'Agenzia delle Entrate occupava da sola i primi posti. MAX_CHARS resta 1200, k resta 5. Provato anche un glossario delle sigle (TUIR, TFR): non serve, escluso. Con l'ibrida senza il limite per fonte T01 restava al 7° posto. L'indice `.qdrant/` va ricostruito con `grounded-payroll-agent ingest`.
- 26/11, cartella e storia git: la cartella del piano è `intent/chatbot-normativo/`, senza data. Al passo 14 `main` si ricostruisce dal contenuto finale con 8 commit logici, uno per area, dalla base del progetto alla valutazione: su GitHub va solo quella storia.
- 26/11, passo 11: la valutazione confronta tre modelli, Haiku 5.5, Sonnet 5.5 e Opus 5.5, con un giro ciascuno (`grounded-payroll-agent eval --model`), tetto di 5 dollari in tutto. Vince il modello più economico che supera tutte le soglie di D4, non quello con un punto in più: con 17 domande una domanda di differenza può essere il caso. Se due modelli superano le soglie con costo simile, si ripete il giro solo su quei due. Ogni giro salva `evals/giri/<modello>.json` e `evals/report.md` mette i modelli in una tabella. Prezzi dei tre modelli in `config.py` (D8).
- 26/11, passo 11, primo confronto (0,86 dollari): Haiku 5.5 15/17 e soglie superate, Sonnet 5.5 15/17 e Opus 5.5 16/17 sotto soglia per N05. Causa di N05: l'output degli strumenti è JSON, un a capo diventa `\n` e R14 non leggeva la cifra dopo (50%, 66,66%). Corretto in `numbers.py`: R14 legge le stringhe JSON decodificate. T01 (TUIR al 2027): Haiku e Sonnet rispondono 43% dalla scheda dell'Agenzia delle Entrate, che non aveva data di fine e restava valida nel 2027. La scheda ora ha `valido_al` 31/12/2026, anche nelle sue righe di `kb/parametri.yaml`. Secondo giro dei tre modelli, D6 a 6 giri (spesa totale 1,73 dollari): Haiku 5.5 16/17 e soglie superate (errata T05: diceva che il dipendente non esiste e dava comunque il minimo di legge); Sonnet 5.5 e Opus 5.5 17/17, ma una cifra senza riscontro ciascuno in T01: nel rifiuto ripetono "50.000" della domanda, che non è nell'output degli strumenti, e R14 sostituisce il rifiuto con il suo messaggio. Modello di default: Haiku 5.5 (`config.MODEL`), il più economico che supera le soglie; i test live e la chat lo usano.
- 26/11, passo 12: azioni allo SHA (checkout v7.0.1, setup-uv v10.4.0, cache v6.1.0, lette con `gh api` il 26/11/2026). Dependabot con gli ecosistemi `uv` e `github-actions`, confermati nella tabella dei package manager della doc di GitHub.
- 26/11, passo 10: i valori attesi hanno la frase della fonte copiata alla lettera (`frase`, e `fonte` quando è diversa da `fonte_attesa`). Un test unitario controlla che la frase esista nel testo e contenga il valore.
- 27/11, passo 14: dalla review, `changes` scriveva una fonte non scaricata come "sparita" (cioè abrogata). Ora la scrive in "non lette" e il codice di uscita resta 1. Test in `tests/test_cli.py`.
- 27/11, passo 14: dalla review, tre buchi di R14 in `numbers.py`, provati con uno script: la cifra dopo "art. 10," veniva assorbita nel riferimento; date, URL, titoli e punteggi dell'output degli strumenti contavano come prove; un numero tra 1900 e 2099 con un'unità ("2000 euro") era saltato come anno. Corretti, con un test ciascuno in `tests/test_numbers.py`. Giro di Haiku 5.5 dopo la correzione (D6 a 7 giri): 17/17, 0 cifre senza riscontro, 0,0120 dollari; spesa totale 1,7422 dollari. Sonnet 5.5 e Opus 5.5 non sono rifatti: il loro giro è del 26/11, con R14 di prima.
- 27/11, passo 14: un audit trova "7,41%" in N09 di Haiku, cifra assente dalle fonti ma passata da R14. Causa: il ToolMessage della risposta strutturata contava come prova (Decisione 16). Corretto; giro dei tre modelli con lo stesso codice (D6 a 10 giri): nessuno sopra le soglie, per "50.000" della domanda in T01 e per date scritte GG-MM-AAAA e GG.MM.AAAA che R14 non riconosceva. Di quel giro resta solo il costo in `evals/giri/spesa.jsonl`. Corretti i formati di data e la Decisione 9; nuovo giro dei tre modelli (D6 a 13 giri): 17/17 e 0 cifre senza riscontro per tutti, spesa totale 3,5880 dollari.

## Files that change
Tutti nuovi, dentro `grounded-payroll-agent/`, salvo dove è scritto:
- `pyproject.toml` (marker pytest `retrieval` e `live`), `uv.lock`, `.python-version`, `.env.example`
- `fonti.yaml`, `kb/testi/<id>.txt` (10), `kb/versioni/AAAA-MM-GG.json`, `kb/parametri.yaml`, `data/azienda_demo.json`
- `src/grounded_payroll_agent/`: `__init__.py`, `config.py` (percorsi, variabili, prezzi), `cli.py` (`ingest`, `changes`, `chat`, `eval`), `retry.py`, `sources.py`, `ingest.py`, `store.py`, `params.py`, `company.py`, `mcp_server.py`, `agent.py`, `numbers.py`
- `evals/domande.yaml`, `evals/run.py`, `evals/report.md`, `evals/giri/<modello>.json`, `evals/giri/spesa.jsonl`
- `tests/`: `test_env.py`, `test_mcp_roundtrip.py`, `test_retry.py`, `test_sources.py`, `test_params.py`, `test_company.py`, `test_ingest.py`, `test_store.py`, `test_changes.py`, `test_retrieval.py`, `test_numbers.py`, `test_agent.py`, `test_agent_live.py`, `test_eval_grade.py`, `test_eval_guard.py`, `test_cli.py`, `tests/fixtures/`. I test unitari usano un embedding finto (vettori da hash) su un indice temporaneo.
- `.github/workflows/ci.yml`, `.github/dependabot.yml`, `README.md`, `LICENSE`, `SECURITY.md`
- Modificati: `CLAUDE.md` (sezione "Comandi" e uv), `intent/chatbot-normativo/spec.md`

## Prerequisiti
1. Nome ed email noreply di GitHub per i commit e licenza MIT: servono al passo 1. (spec concern 8)
2. `ANTHROPIC_API_KEY` in `grounded-payroll-agent/.env` locale e tetto di spesa sul conto Anthropic: servono al passo 8. (spec concern 6)

## Order of work
Ogni passo finisce con un comando che dà pass o fail e con un commit sul branch `feat/2026-11-26-chatbot-normativo`. `source-checker`, `verifier` e `reviewer` sono controlli in più, non sostituiscono il comando.

**Giorno 1: dalla fonte alla risposta**
1. **Base.** Commit iniziale `chore:` su `main` con i file che ci sono già, poi il branch. `uv init`, dipendenze, `.python-version`, `.env.example`, `config.py`, sezione "Comandi" di `CLAUDE.md`. `test_env.py`: import, un embedding, una collezione Qdrant in `tmp_path`. `test_mcp_roundtrip.py`: server MCP minimo via stdio, strumenti caricati con `langchain[mcp]`, una chiamata senza LLM. Se il giro MCP non funziona entro un'ora: client MCP ufficiale (`ClientSession` + `stdio_client`) con gli strumenti avvolti in `StructuredTool`; poi, se serve, funzioni Python dirette. Pass: `uv run pytest tests/test_env.py tests/test_mcp_roundtrip.py`. (R19; spec concern 1)
   Fatto (26/11/2026).
2. **Fonti (massimo 1 ora e mezza, D7).** `source-checker` conferma prima i riferimenti: circolare INPS 6/2026, circolare INPS 2025, articoli, norma che abroga il TUIR. Poi `retry.py` (tenacity: 3 tentativi, attese crescenti, pausa tra le richieste), `fonti.yaml` con 10 fonti, `sources.py` (AKN, PDF, HTML), `kb/testi/`. Pass: `uv run pytest tests/test_retry.py tests/test_sources.py` (fixture di un AKN, un PDF, un HTML) e 10 file in `kb/testi/`. (R1, R2, R10; spec concern 2, 3)
   Fatto (26/11/2026).
3. **Parametri e azienda finta.** `kb/parametri.yaml` con la frase citata per ogni valore; `params.py` con le righe multiple e `conflict`; `data/azienda_demo.json` (D2); `company.py` con errori simulati e ferie minime. Pass: `uv run pytest tests/test_params.py tests/test_company.py` (ogni frase citata esiste alla lettera nel testo; errori ripetibili con il seed). (R6, R9, R10)
   Fatto (26/11/2026).
4. **Indice e versioni.** Parti per articolo (AKN) o paragrafo (PDF, HTML) con i metadati; `kb/versioni/`; indice; ricerca con filtro per data; `changes`. Pass: `uv run pytest tests/test_ingest.py tests/test_store.py tests/test_changes.py`. (R3, R4, R5, R7)
   Fatto (26/11/2026).
5. **Domande, prima parte.** `evals/domande.yaml` con le 17 domande, la data, il tipo di controllo (`value`, `source`, `refusal`, `conflict`) e la fonte e l'articolo attesi. Senza valori numerici: arrivano al passo 9. Pass: `uv run pytest tests/test_retrieval.py --collect-only` legge il file senza errori. (R16)
   Fatto (26/11/2026).
6. **Test del recupero.** `test_retrieval.py` (marker `retrieval`): per ogni domanda con fonte attesa, fonte e articolo tra i primi k risultati alla data della domanda. Si regolano solo la dimensione delle parti e k. Pass: `uv run pytest -m retrieval`. (R24)
   Fatto (26/11/2026).
7. **Server MCP.** `mcp_server.py` con `search_norms`, `get_parameter`, `get_employee`; log solo su stderr; indice da `PAYROLL_QDRANT_PATH`. `test_mcp_roundtrip.py` passa ai 3 strumenti veri su un indice in `tmp_path`. Pass: `uv run pytest tests/test_mcp_roundtrip.py`. (R8)
   Fatto (26/11/2026).
8. **Agente, controllo dei numeri, chat.** `doc-researcher` su `effort`, prompt caching e `fallbacks` in `langchain-anthropic`. `agent.py` (prompt di sistema, schema della risposta, domande numeriche via `get_parameter`), `numbers.py` (D3), `chat` con domanda come argomento, sessione interattiva e `--data`. Pass: `uv run pytest tests/test_numbers.py` e `uv run pytest -m live tests/test_agent_live.py`: 3 domande fisse (un parametro, una regola, un dipendente) con lo schema completo e il controllo R14 superato. (R11-R15)
   Fatto (26/11/2026).
9. **Tappa usabile e revisione del codice.** La chat risponde con fonte e cifra controllata. Revisione tecnica del codice: ogni scelta senza un motivo scritto va in una lista per "Decisioni". Pass: la tappa è il passo 8 verde. (spec concern 5, 9)
   Fatto (26/11/2026, nessun commit di codice: la tappa è il passo 8 verde; la revisione tecnica e le sue risposte sono nella sezione "Decisioni").

**Giorno 2: misura e pubblicazione**
10. **Domande, seconda parte, e congelamento.** Valori attesi in `evals/domande.yaml`, ognuno controllato da `source-checker`; una domanda senza conferma esce (D4). Commit dedicato. Pass: `evals/run.py` si ferma se `evals/domande.yaml` ha modifiche non committate (`git diff --quiet`). (R16, R25)
   Fatto (26/11/2026).
11. **Valutazione.** `evals/run.py`: controlli per tipo, stessa normalizzazione di R14, `evals/report.md` con data, modello, punteggi, costo (input meno cache, cache a parte, prezzi di D8), latenza media; codice di uscita diverso da 0 sotto soglia. Al massimo i giri di D6. Dopo un giro si corregge il codice, non le domande. Pass: `uv run grounded-payroll-agent eval`. (R17, R18, R25)
   Fatto (26/11/2026).
12. **CI e file del repository.** `ci.yml` (Python 3.12, setup-uv con cache, cache del modello di embedding, `uv run pytest -m "not live"`, azioni allo SHA), `dependabot.yml`, `LICENSE` MIT, `SECURITY.md`. Pass: lo stesso comando della CI verde in locale. (R20, R23)
   Fatto (26/11/2026).
13. **README.** Prima riga: non è consulenza legale. Cosa fa, comando unico, schema, numeri di `evals/report.md` con la data (anche sotto soglia), limiti, attribuzione CC BY 4.0, "Decisioni". Pass: ogni cifra del README esiste in `evals/report.md` o in una fonte (`source-checker`), e il comando del README funziona su una copia pulita. (R21, R22)
   Fatto (26/11/2026).
14. **Chiusura.** `verifier`, poi `reviewer`, correzioni, revisione tecnica delle scelte, pull request verso `main`. Il push avviene dopo il controllo dei segreti in tutta la storia. (spec concern 7, 9)

**Ordine dei tagli** (spec concern 5): risposte lente simulate (R9), poi `changes` (R5), poi la sessione interattiva della chat (resta la domanda come argomento). Non si tagliano R14, R16-R18, R20, R24, R25.

## Risks
- **Giorno 1 pieno.** Contiene i tre passi rischiosi (MCP, download, recupero). Freni già nel piano: un'ora per il giro MCP, un'ora e mezza per le fonti, modello di embedding fisso. Se a metà giornata il passo 4 non è finito, il passo 8 slitta al mattino del giorno 2 e i tagli partono subito. (spec concern 5)
- **Passo 6 (recupero).** Se la fonte attesa non arriva tra i primi k: parti più piccole, k più alto, titolo dell'articolo aggiunto al testo della parte. (pre-mortem)
- **Dipendenze MCP.** `langchain.mcp` è beta e usa `fastmcp` 4, che può chiedere una versione di `mcp` diversa dalla 2.3: se uv non risolve, ripiego del passo 1. (spec concern 1)
- **Funzioni di Opus 5.5 nel wrapper.** Se `effort` o `fallbacks` non passano da `langchain-anthropic`: `effort` di default, e `stop_reason == "refusal"` diventa un rifiuto motivato. (passo 8)
- **Costo.** [Ipotesi] 1,5-2 dollari per giro con il caching, più le prove del passo 8. Misurato: da 0,01 a 0,53 dollari per giro e 3,5880 dollari in 13 giri, sotto il tetto di 5 (`evals/report.md`). (spec concern 6)
- **Rete in CI.** Il test del recupero scarica il modello (1 GB) da Hugging Face: cache in CI; se la rete fallisce, il test fallisce in modo visibile, non passa a vuoto.
- **Alternative scartate:** `langchain-mcp-adapters` (non mantenuto); `create_react_agent` (deprecato); `multilingual-e5-large` (2,2 GB, prefissi a mano); Qdrant server o Docker (non serve); giudice LLM (sostituito dai controlli per tipo); estrazione LLM dei parametri (sarà la modifica successiva, il radar delle norme).

## Proof
Provato prima della pull request:
- `uv run pytest -m "not retrieval and not live"`: test unitari senza rete né chiavi (R19), incluso il giro MCP senza LLM (R8).
- `uv run pytest -m retrieval`: recupero alla data per ogni domanda con fonte (R24).
- `uv run pytest -m live`: 3 domande reali con schema e controllo dei numeri (R11-R15).
- `uv run grounded-payroll-agent eval`: 17 domande (o N, D4), report con punteggi, costo e latenza (R17, R18). Si guarda `evals/report.md`.
- `source-checker` su `evals/domande.yaml`, `kb/parametri.yaml`, README; poi `verifier` e `reviewer`.

Non provabile prima del push:
- La CI su GitHub (R20): si controlla al primo push, nella scheda Actions.
- Il download nel tempo: le pagine ufficiali possono cambiare; `changes` lo segnala alla prossima esecuzione. (spec concern 2)

## Decisioni (nel README le principali)

Dalla revisione del codice del passo 9 e dalla chiusura del passo 14. Il passo 13 scrive le principali nella sezione "Decisioni" del README. Le voci 11, 14 e 15 sono scenari non costruiti: sono in "Dopo", con lo stesso numero.

1. Il controllo dei numeri (R14) verifica che una cifra esista nell'output degli strumenti, non che venga dalla riga giusta: con i valori 2025 e 2026 nello stesso output, 120.607,00 passa anche come valore 2026.
2. Date, anni e numeri di articolo non si controllano (D3): un "art. 99" inventato passa.
3. Le fonti citate in `sources` non si confrontano con quelle restituite dagli strumenti: il test live controlla solo che l'URL inizi con `https://`.
4. Senza data nella domanda vale la data di oggi, scritta in "Valida al"; non si chiede l'anno. Il rischio è nei primi giorni dell'anno, quando l'utente può volere ancora il valore di dicembre.
5. Ricerca ibrida (significato più parole esatte con BM25, fuse con RRF): la sola ricerca per significato premiava la fonte discorsiva, 10 domande su 13 contro 13 su 13.
6. Al massimo 2 parti per fonte nei primi 5 risultati: porta la norma giusta, ma a volte riempie i posti con fonti poco utili. Il valore 2 si verifica al passo 11.
7. Strumenti in un server MCP via stdio: si riusano da qualsiasi client MCP e la chiave API non arriva al processo degli strumenti; il prezzo è circa 4 secondi all'avvio (server più modello di embedding) e un processo in più.
8. Le domande della valutazione sono congelate con un commit e `evals/run.py` si ferma se cambiano (`git diff --quiet`): dopo un giro si corregge il codice, non le domande.
9. Il controllo dei numeri accetta le cifre dell'output degli strumenti e quelle della domanda. Motivo: nei giri con il controllo corretto (Decisione 16) un rifiuto corretto che ripeteva "50.000" della domanda veniva sostituito dal messaggio di R14 e nessun modello superava le soglie (dettaglio in "Scostamenti", 27/11, passo 14). Una cifra ripetuta dalla domanda non è inventata. Il rischio: una cifra sbagliata nella domanda, ripetuta come valore, non si ferma.
10. Il modello di default è Haiku 5.5. Nei giri del 27/11, con lo stesso codice, i tre modelli fanno 17/17 con 0 cifre senza riscontro e superano le soglie; Haiku costa circa 36 volte meno di Opus 5.5 (0,0109 contro 0,3960 dollari per 17 domande) e risponde in circa metà tempo (3,47 contro 6,52 secondi).
12. Prompt injection nei testi delle fonti: nessuna difesa nel prompt (27/11/2026). Il prompt di sistema (`agent.py`) non dice che il testo degli strumenti è un dato, non un'istruzione. Protegge invece la catena: i testi sono in `kb/testi/` nel repository e `ingest` non legge il web senza `--download`; un testo cambiato entra solo con un commit che si legge; i valori numerici vengono da `kb/parametri.yaml`, scritto a mano e controllato dai test; gli strumenti sono in sola lettura e il processo MCP non ha la chiave API, quindi il danno massimo è una risposta sbagliata. R14 non protegge: una cifra scritta nel testo dell'attacco è nell'output degli strumenti e passa. Correzione possibile (Dopo): una regola nel prompt che tratta i risultati come dati, e per i valori numerici solo le cifre di `get_parameter` come prove.
13. Parti per articolo (leggi) e per paragrafo (PDF, HTML), non blocchi di lunghezza fissa (27/11/2026): l'articolo è l'unità che si cita, quindi ogni parte ha il suo riferimento e il suo URL, e la fonte in `sources` è precisa. Un articolo lungo (per esempio l'art. 19 del D.Lgs. 81/2015) si divide per frasi in pezzi di al massimo 1200 caratteri (`MAX_CHARS` in `ingest.py`); ogni pezzo tiene lo stesso riferimento e il testo per l'embedding comincia con titolo e articolo. Nell'indice di oggi ci sono 175 parti e la più lunga ha 1200 caratteri: si stima che stia sotto i 512 token del modello, ma non è misurato con il tokenizer. Il prezzo: un comma diviso dal comma a cui rimanda (1-bis da 1) può arrivare da solo tra i risultati.
16. Contano come prove per R14 solo i risultati di `search_norms`, `get_parameter` e `get_employee` (27/11/2026). Senza output strutturato nativo (il profilo di LangChain lo dà falso per Haiku 5.5, vero per Sonnet 5.5 e Opus 5.5) `create_agent` aggiunge un ToolMessage con la risposta stessa ("Returning structured response: ..."): prima `finalize` lo contava tra le prove, e con Haiku ogni cifra della risposta era prova di sé stessa. Il test è in `tests/test_agent.py`.

## Dopo (fuori perimetro)
Radar delle norme (modifica successiva) con estrazione LLM e pull request settimanale (`intent/radar/`); pagina HTML; Docker; un contratto collettivo come fonte privata locale; conversione delle ferie in giorni e pro rata.

Scenari valutati e non costruiti (numerati come le Decisioni):

11. Un giro solo non misura l'accuratezza (27/11/2026). Ogni giro serve a vedere dove e perché le risposte sbagliano, e la correzione va nel codice, non nelle domande: le correzioni nate dai primi giri sono in "Scostamenti" (passo 11). I giri però non sono ripetizioni: tra un giro e l'altro il codice cambia, e T05 di Haiku passa da errata a corretta senza una modifica che la riguarda. Quindi la scelta di Haiku dice "supera le soglie al costo più basso", non "è il modello più accurato". Per una scelta affidabile servono più giri per modello con lo stesso codice, e si contano le domande che passano in tutti i giri. Qui non si fa, per il limite di 2 giorni e il tetto di D6.
14. Da prototipo a servizio per molti clienti (27/11/2026). R14 e le fonti datate restano uguali. Qdrant passa a server con una sola collezione e un campo cliente indicizzato (`is_tenant=True`), non una collezione per cliente, perché ogni collezione ha un costo fisso (https://qdrant.tech/documentation/manage-data/multitenancy/). Le norme stanno in una collezione condivisa; per cliente cambia solo il contratto collettivo. Prima cambiano due cose: il cliente viene dall'autenticazione dentro gli strumenti, non dal modello (oggi `get_employee` prende solo il nome), e il server MCP diventa un servizio sempre acceso (costo di avvio in Decisione 7). Il filtro cliente lo applica sempre il codice; le statistiche di BM25 sono di tutta la collezione, salvo quelle per cliente delle versioni recenti di Qdrant.
15. Il controllo dei numeri (R14) resta in produzione (27/11/2026): è prudente, meglio un rifiuto in più che una cifra inventata. Si misura contando i falsi blocchi e le cifre sbagliate che passano. Nei giri del 27/11 con lo stesso codice, su 51 risposte: 0 blocchi e 0 risposte con un valore sbagliato. Prima della correzione della Decisione 16, con Haiku 5.5 il controllo non bloccava niente: in N09 è passata "7,41%", una cifra calcolata dal modello che non è in nessuna fonte. Le cifre sbagliate che passano si contano solo dove il valore giusto è noto, cioè nelle domande di `evals/domande.yaml`; in produzione serve un campione di risposte rilette da un consulente del lavoro.
