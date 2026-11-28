# grounded-payroll-agent

[![CI](https://github.com/nicholasdotto2-cyber/grounded-payroll-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/nicholasdotto2-cyber/grounded-payroll-agent/actions/workflows/ci.yml)

**Non è consulenza legale.** Le risposte citano fonti ufficiali, ma vanno sempre validate con il consulente del lavoro.

Chatbot da riga di comando su paghe e lavoro in Italia. Risponde a una domanda con la fonte ufficiale, l'articolo o il paragrafo, e la data a cui il valore è valido. Se le fonti non bastano, rifiuta e dice perché. Se due fonti si contraddicono, lo scrive.

**Stack:** Python 3.12, agente LangChain, strumenti in un server MCP (stdio), ricerca ibrida (significato e BM25) su Qdrant locale, API Anthropic. Valutato su 17 domande con tre modelli.

Esempio reale, dal giro di valutazione con `claude-haiku-5-5` del 2026-11-27 (`evals/giri/claude-haiku-5-5.json`, domanda N01). "Valida al" è la data della domanda nella valutazione: in chat, senza `--data`, è la data di oggi.

```
> Qual è il massimale annuo della base contributiva INPS per il 2026?

Il massimale annuo della base contributiva e pensionabile INPS per il 2026 è 122.295,00 euro.
Fonti:
- inps-circ-6-2026, Massimale annuo della base contributiva e pensionabile: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/01/Circolare_15151/Allegati/16546_Circolare-numero-6-del-30-01-2026.pdf
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

## Cosa fa

- **Knowledge base con versioni.** 10 fonti ufficiali in `fonti.yaml` (circolari INPS, schede INPS e Agenzia delle Entrate, norme da Normattiva), ognuna con le date di validità. I testi sono in `kb/testi/`, l'impronta di ogni versione è in `kb/versioni/`.
- **Risposte alla data.** La domanda può avere una data (`--data 2025-06-01`): la ricerca usa solo le fonti valide a quella data.
- **Parametri con la frase della fonte.** `kb/parametri.yaml` contiene i valori numerici, ognuno con la frase copiata dalla fonte. Un test controlla ogni frase nel testo della fonte.
- **Controllo dei numeri.** Ogni cifra della risposta deve esistere nell'output degli strumenti. Se una cifra non ha riscontro, la risposta non si mostra.
- **Azienda demo inventata.** 5 dipendenti finti in `data/azienda_demo.json`, letti come da un'API, per le domande su un dipendente.
- **Cambi delle fonti.** `grounded-payroll-agent changes` scarica di nuovo le fonti e dice quali sono cambiate dall'ultima versione.

## Come si avvia

Serve [uv](https://docs.astral.sh/uv/). uv installa Python 3.12 e le dipendenze da solo. Si usa dal clone del repository: la knowledge base e le valutazioni sono nei file del repository, non nel pacchetto.

1. Copia `.env.example` in `.env` e scrivi la tua `ANTHROPIC_API_KEY`.
2. Prepara la knowledge base dai testi del repository:

   ```
   uv run grounded-payroll-agent ingest
   ```

   Al primo avvio il comando scarica il modello di embedding (circa 1 GB) in `.cache/fastembed`. L'indice va in `.qdrant/`. Le due cartelle non sono nel repository.
3. Fai una domanda:

   ```
   uv run grounded-payroll-agent chat "Qual è il massimale annuo della base contributiva INPS per il 2026?"
   ```

   Senza domanda si apre una sessione interattiva. Con `--data AAAA-MM-GG` scegli la data di riferimento.

Altri comandi:

| Comando | Cosa fa |
|---|---|
| `uv run grounded-payroll-agent ingest --download` | scarica prima le fonti dai siti ufficiali (sovrascrive `kb/testi/`) |
| `uv run grounded-payroll-agent changes` | confronta le fonti di oggi con l'ultima versione |
| `uv run grounded-payroll-agent eval --model claude-haiku-5-5` | valuta le domande di `evals/domande.yaml` (spende: tetto in dollari nella variabile `PAYROLL_EVAL_BUDGET_USD`, default 5) |
| `uv run pytest -m "not retrieval and not live"` | test unitari, senza rete e senza chiavi |
| `uv run pytest -m retrieval` | test del recupero con il modello di embedding |
| `uv run pytest -m live` | test con l'API Anthropic (spende) |

## Schema

```
fonti.yaml -> ingest -> kb/testi/*.txt + kb/versioni/*.json -> indice Qdrant locale (.qdrant/)
kb/parametri.yaml (frasi della fonte controllate dai test)

domanda + data -> agente LangChain -> client MCP -> server MCP (stdio)
                                                     |-> search_norms  -> Qdrant (significato + BM25)
                                                     |-> get_parameter -> kb/parametri.yaml
                                                     |-> get_employee  -> API finta (data/azienda_demo.json)
risposta -> controllo dei numeri -> riga di comando

evals/domande.yaml -> evals/run.py -> evals/report.md
```

## Valutazione

17 domande congelate in `evals/domande.yaml`: valori numerici, una domanda alla data del 2025, una sul dipendente demo, e 5 trappole (una norma abrogata alla data del 2027, fonti in contraddizione, una domanda fuori ambito, il contratto collettivo assente, un dipendente che non esiste). Soglie: corrette almeno 15, con fonte o rifiuto motivato 17 su 17, 0 cifre senza riscontro. Vince il modello più economico che supera tutte le soglie.

Giri del 2026-11-27, tutti e tre con lo stesso codice (`evals/report.md`):

| Modello | Data | Corrette | Con fonte o rifiuto | Cifre senza riscontro | Costo (dollari) | Latenza media (s) | Soglie superate |
|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | 2026-11-27 | 17 su 17 | 17 su 17 | 0 | 0.0109 | 3.47 | sì |
| claude-opus-5-5 | 2026-11-27 | 17 su 17 | 17 su 17 | 0 | 0.3960 | 6.52 | sì |
| claude-sonnet-5-5 | 2026-11-27 | 17 su 17 | 17 su 17 | 0 | 0.5267 | 8.53 | sì |

Tutti e tre superano le soglie, quindi vince il più economico: il modello di default è `claude-haiku-5-5`. Un giro per modello non misura l'accuratezza: dice quale modello supera le soglie al costo più basso. Spesa di tutti i giri, compresi quelli prima delle correzioni del controllo dei numeri: 3.5880 dollari su un tetto di 5.00.

## Limiti

- Il controllo dei numeri verifica che una cifra esista nell'output degli strumenti, non che venga dalla riga giusta. Con i valori 2025 e 2026 nello stesso output, 120.607,00 passa anche come valore 2026.
- Date, anni e numeri di articolo non si controllano: un "art. 99" inventato passa.
- Le cifre della domanda contano come prove: se la domanda contiene una cifra sbagliata e la risposta la ripete come valore, il controllo non la ferma.
- Le fonti citate nella risposta non si confrontano con quelle restituite dagli strumenti. Il test live controlla solo che l'URL inizi con `https://`.
- Senza data nella domanda vale la data di oggi, scritta in "Valida al". Nei primi giorni dell'anno l'utente può volere ancora il valore di dicembre.
- Nessun testo di contratto collettivo: per le regole del contratto il chatbot rifiuta. Per le ferie dà solo il minimo di legge (4 settimane, art. 10 D.Lgs. 66/2003), senza conversione in giorni e senza pro rata.
- Il prompt di sistema non dice al modello che il testo delle fonti è un dato e non un'istruzione: una frase di prompt injection in una pagina ufficiale può cambiare la risposta, e il controllo dei numeri non la ferma se la cifra è nella stessa frase. Proteggono la catena: i testi sono nel repository e cambiano solo con un commit, i valori numerici sono scritti a mano in `kb/parametri.yaml`, gli strumenti sono in sola lettura.
- Le pagine ufficiali possono cambiare. `grounded-payroll-agent changes` lo segnala, ma non aggiorna da solo la knowledge base.

## Metodo

Costruito con Claude Code seguendo il playbook AI-native SDLC di Anthropic: `intent.md`, poi `spec.md`, poi `plan.md` (in `intent/chatbot-normativo/`), poi il codice, un passo alla volta con un comando che dà pass o fail. Le regole per l'agente sono in `CLAUDE.md` e `REVIEW.md`; i controlli (lettura della documentazione, verifica delle fonti, verifica dei comandi, review) sono subagenti in `.claude/agents/`. Nel codice, R1-R25 sono i requisiti di `spec.md` e D1-D8 le decisioni di `plan.md`. La storia dei commit è riorganizzata in commit logici alla pubblicazione; il lavoro passo per passo, con gli errori trovati e corretti, è in `plan.md` ("Scostamenti durante la costruzione").

## Decisioni

1. **Ricerca ibrida.** Due liste di risultati: una per significato (embedding) e una per parole esatte (BM25, il punteggio classico dei motori di ricerca). Le due liste si fondono con RRF: conta la posizione di un risultato in ciascuna lista. Con la sola ricerca per significato la fonte giusta arrivava in 10 domande su 13; con la ricerca ibrida in 13 su 13.
2. **Al massimo 2 parti per fonte nei primi 5 risultati.** Porta la norma giusta tra i risultati, ma a volte riempie i posti con fonti poco utili.
3. **Qdrant locale su file ed embedding locali (fastembed).** Niente server, niente Docker, niente costo per gli embedding. Il prezzo è un download di circa 1 GB al primo avvio.
4. **Strumenti in un server MCP via stdio.** MCP è il protocollo standard con cui un agente chiama strumenti esterni; qui il server è un processo locale che parla con l'agente da standard input e output. Gli strumenti si riusano da qualsiasi client MCP e la chiave API non arriva al loro processo. Il prezzo è circa 4 secondi all'avvio e un processo in più.
5. **Il controllo dei numeri accetta le cifre dell'output degli strumenti e quelle della domanda.** Motivo: in un giro precedente Sonnet 5.5 e Opus 5.5 rifiutavano T01 in modo corretto, ma ripetevano "50.000" della domanda, e il controllo sostituiva il rifiuto. Una cifra ripetuta dalla domanda non è inventata. Come prove contano solo gli strumenti MCP: senza output strutturato nativo (Haiku 5.5) l'agente aggiunge un messaggio con la risposta stessa, e prima le cifre della risposta contavano come prove di sé stesse.
6. **Domande della valutazione congelate.** `evals/run.py` si ferma se `evals/domande.yaml` ha modifiche non committate. Dopo un giro si corregge il codice, non le domande. Nessun giudice LLM: ogni domanda ha un tipo di controllo (valore, fonte, rifiuto, contraddizione) che il codice applica.
7. **Errori temporanei.** Un 429, un 500 o una risposta lenta si riprovano con attese crescenti, al massimo 3 tentativi. Dopo l'ultimo, l'errore dice cosa non è stato letto e perché.
8. **Haiku 5.5 come default.** Con le stesse soglie costa circa 36 volte meno di Opus 5.5 (0.0109 contro 0.3960 dollari per 17 domande) e risponde in circa metà tempo.

## Fonti e licenze

- Testi di legge da [Normattiva](https://www.normattiva.it), licenza [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.it). Fonte: www.normattiva.it. I testi in `kb/testi/` sono estratti dalle pagine e dagli export ufficiali.
- Circolari e schede dell'INPS e dell'Agenzia delle Entrate: URL ufficiale di ogni fonte in `fonti.yaml`.
- Codice: licenza MIT (`LICENSE`). Segnalazioni di sicurezza: `SECURITY.md`.
