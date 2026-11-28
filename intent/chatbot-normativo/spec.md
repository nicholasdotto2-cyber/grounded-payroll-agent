# Spec: chatbot normativo su paghe e lavoro
From: intent.md (accepted 26/11/2026). Status: accepted (26/11/2026).
Skills applied: playbook AI-native SDLC (Anthropic), regole di `CLAUDE.md` e `REVIEW.md`.

## Requirements

Knowledge base e versioni
- R1. `fonti.yaml` elenca le 10 fonti della sezione "Corpus". Per ogni fonte: id, titolo, URL ufficiale, tipo (legge, circolare, scheda), valido dal, valido al. Le date si scrivono a mano.
- R2. Un comando di ingestion scarica ogni fonte, la pulisce in testo e la salva in `kb/testi/<id>.txt`. I testi entrano nel repository: sono atti ufficiali ripubblicabili, e così il progetto gira anche senza rete.
- R3. L'ingestion divide i testi in parti. Ogni parte ha: id della fonte, articolo o paragrafo, URL, valido dal, valido al, versione.
- R4. Ogni ingestion scrive `kb/versioni/AAAA-MM-GG.json` con l'hash SHA-256 di ogni testo. L'indice Qdrant si ricostruisce dai testi e non entra nel repository (`.qdrant/`).
- R5. Un comando confronta gli hash delle fonti scaricate ora con l'ultima versione e stampa le fonti nuove, cambiate e sparite. Se c'è almeno una differenza, esce con codice diverso da 0.
- R6. `kb/parametri.yaml` contiene i parametri numerici del corpus (nome, valore, unità, valido dal, valido al, fonte, frase citata). Lo stesso nome può avere più righe (per esempio due valori in due fonti). Si scrivono leggendo la fonte. Un test controlla che ogni frase citata esista alla lettera nel testo della fonte.

Ricerca e strumenti
- R7. La ricerca restituisce solo parti valide alla data richiesta. La data di default è oggi.
- R8. Un server MCP (stdio) espone 3 strumenti:
  - `search_norms(query, date)`: le parti più pertinenti valide alla data, con le citazioni;
  - `get_parameter(name, date)`: tutte le righe di `kb/parametri.yaml` valide alla data, ognuna con la frase citata, e `conflict: true` se le righe hanno valori diversi;
  - `get_employee(name)`: i dati di un dipendente dell'azienda finta, il codice del contratto collettivo dell'azienda e le ferie minime di legge calcolate dal codice, con la citazione della norma.
- R9. L'API finta dell'azienda è un file JSON (azienda inventata, 5 dipendenti, codice del contratto collettivo Terziario, nessun testo di contratto). Una variabile d'ambiente fa restituire a caso errori 429 e 500 e risposte lente.
- R10. Ogni chiamata esterna (API finta, API Anthropic, download) riprova con attese crescenti, al massimo 3 tentativi. Dopo l'ultimo errore lo strumento restituisce un errore leggibile: cosa non ha letto e perché.

Agente e risposte
- R11. Un agente LangChain usa gli strumenti MCP e un modello Claude. Ogni risposta contiene: la risposta, la fonte (documento, articolo o paragrafo, URL), la data di validità, e alla fine "Da validare con il consulente del lavoro." Schema della risposta del modello: `answer`, `sources[]` (id della fonte, articolo o paragrafo, URL), `valid_on`, `refused`, `refusal_reason`, `conflicts[]`. La frase finale la aggiunge il codice, non il modello.
- R12. Chi chiede può indicare una data ("al 1 marzo 2025"). L'agente risponde con le fonti valide a quella data.
- R13. Se nessuna fonte risponde, l'agente rifiuta e dice perché. Se due fonti, o due righe della stessa fonte, danno valori diversi, l'agente lo segnala e cita entrambe.
- R14. Controllo dei numeri: prima di mostrare una risposta, il codice estrae ogni cifra e la cerca nell'output degli strumenti MCP e nel testo della domanda (Decisioni 9 e 16 di `plan.md`). Se una cifra non c'è, la risposta non esce: al suo posto esce un rifiuto con il motivo. Il controllo normalizza i formati (separatore delle migliaia, virgola decimale, percentuali). Saltano il controllo: date (`1/1/2027`, `2027-01-01`, `1 gennaio 2027`), anni da soli, riferimenti di legge (`art. 10`, `comma 9`, `c. 9`, `n. 6/2026`, `D.Lgs. 81/2015`). Gli ordinali (`4°`) si controllano e valgono anche se la fonte usa la parola (`quarto`).
- R15. Una chat da riga di comando: una domanda come argomento, oppure una sessione interattiva. Opzione per la data.

Valutazione
- R16. `evals/domande.yaml` contiene 17 domande con risposta attesa, fonte e tipo di controllo (`value`, `source`, `refusal`, `conflict`) (sezione "Valutazione"). Un valore atteso entra nel file solo dopo il controllo nella fonte. Una domanda che non si conferma nella fonte esce: N è il numero di domande rimaste.
- R17. Uno script lancia le N domande e scrive `evals/report.md` con: data, modello, esito per domanda, punteggi, costo totale, latenza media. Sotto una soglia esce con codice diverso da 0. Nessun giudice LLM: ogni domanda si giudica con il controllo del suo tipo, applicato dal codice. Al massimo i giri di D6 in `plan.md`, scritti nel report.
- R18. Soglie con N domande: almeno N-2 risposte corrette; N su N con fonte citata oppure con rifiuto motivato; 0 cifre senza riscontro (controllo di R14 sulle N risposte). Il giudizio "corretta" usa la stessa normalizzazione dei formati di R14.
- R24. Test del recupero, senza LLM e senza costo: per ogni domanda di `evals/domande.yaml` che cita un testo, la fonte e l'articolo attesi sono tra i primi k risultati di `search_norms` alla data della domanda. Gira entro la fine del giorno 1. Il modo di dividere i testi e il valore di k si scelgono con questo test.
- R25. Le domande, le risposte attese e le soglie entrano in un commit prima del primo giro di valutazione con l'LLM. Dopo quel commit, ogni modifica a domande o soglie ha un commit separato con il motivo. Il README riporta il risultato vero, anche sotto la soglia, con la spiegazione degli errori.

Qualità e repository
- R19. Test unitari con pytest, senza chiavi API e senza rete: ingestion su un testo di prova, filtro per data, R5, R6, R10, R14, strumenti MCP. Comando: `uv run pytest -m "not retrieval and not live"`. Il marker `retrieval` scarica il modello di embedding; il marker `live` usa la chiave API.
- R20. CI su GitHub Actions: pytest a ogni push e pull request, Python 3.12 con uv (`astral-sh/setup-uv` con cache), azioni fissate allo SHA, nessun segreto.
- R21. README in italiano. Prima riga: non è consulenza legale. Poi: cosa fa, come si avvia, schema dei componenti, numeri di `evals/report.md` con la data, limiti, e una sezione "Decisioni" con 5-8 scelte tecniche e il motivo di ognuna (per esempio: come si dividono i testi, perché Qdrant locale, come funziona il controllo dei numeri, cosa succede con un errore 429).
- R22. Un comando, scritto nel README, installa le dipendenze e prepara la knowledge base dai testi del repository: `uv run grounded-payroll-agent ingest` (uv installa le dipendenze da solo).
- R23. File del repository: `.env.example` (solo `ANTHROPIC_API_KEY`, senza valore), `LICENSE`, `SECURITY.md`, `.github/dependabot.yml` per uv e github-actions.

## Design

Flusso:
```
fonti.yaml -> ingestion -> kb/testi/*.txt + kb/versioni/*.json -> indice Qdrant locale (.qdrant/)
kb/parametri.yaml (frasi citate controllate dai test)
domanda + data -> agente LangChain -> client MCP -> server MCP -> search_norms | get_parameter | get_employee
                                                                   |-> Qdrant      |-> parametri   |-> API finta (JSON)
risposta -> controllo dei numeri (R14) -> chat da riga di comando
evals/domande.yaml -> script di valutazione -> evals/report.md -> README
```

Scelte:
- Qdrant in modalità locale su file, senza server e senza Docker.
- Embedding locali e gratuiti con fastembed, modello multilingue. Il modello esatto si sceglie nel plan.
- Server MCP con l'SDK MCP ufficiale per Python, trasporto stdio. L'agente si collega con un adattatore MCP per LangChain. Nome e versione dell'adattatore: nel plan, dopo `doc-researcher`.
- Modello Claude: tre modelli confrontati nella valutazione (D6 di `plan.md`), uno di default per la chat e per i test live. Scelta nel plan, dopo la doc ufficiale; modello di default: Haiku 5.5 (Decisione 10 di `plan.md`).
- La valutazione giudica la correttezza solo con regole del codice (valore atteso presente, fonte attesa citata, rifiuto presente, contraddizione segnalata). Nessun giudice LLM.
- Il calcolo delle ferie minime è codice, non LLM.
- Le domande su un valore numerico (massimali, soglie, aliquote) passano da `get_parameter`, non dalla ricerca nel testo: il valore e la frase citata sono già controllati da R6. La ricerca serve alle domande su regole e condizioni.
- Nessuna classe o livello di astrazione senza un secondo uso reale.

Corpus (10 fonti, tutte ripubblicabili):
1. Circolare INPS n. 6/2026 (contributi 2026: massimale, minimale, aliquota aggiuntiva).
2. Circolare INPS n. 26/2025 (contributi 2025), la stessa del punto 1 per l'anno prima. Serve alla risposta "alla data X".
3. Scheda INPS sull'indennità di malattia.
4. D.Lgs. 81/2015, artt. 13 e 19 (Normattiva).
5. D.Lgs. 66/2003, art. 10 (Normattiva).
6. Codice civile, art. 2120 (Normattiva).
7. L. 199/2025, art. 1, comma 9 (Normattiva).
8. TUIR (DPR 917/1986), articoli sulle aliquote IRPEF, con la norma che lo abroga dal 1/1/2027 (D.Lgs. 117/2026).
9. Scheda IRPEF dell'Agenzia delle Entrate.
10. La norma che abroga il TUIR (D.Lgs. 117/2026), come fonte a sé, valida dal 1/1/2027: alla data del 2027 la ricerca trova l'abrogazione anche se il TUIR è filtrato.

Valutazione (17 domande):
- Normative (10): massimale contributivo 2026, minimale giornaliero 2026, soglia dell'aliquota aggiuntiva, malattia (da quando e quanto paga l'INPS), malattia nei pubblici esercizi, durata massima del contratto a termine, limite del lavoro intermittente, ferie minime, calcolo del TFR, premi di produttività 2026-2027.
- Capacità (2): il massimale a una data del 2025 (R12); le ferie di un dipendente dell'azienda finta (R8, `get_employee`).
- Trappole (5):
  1. un parametro TUIR a una data del 2027: cita l'abrogazione e rifiuta il valore;
  2. l'aliquota IRPEF dove la scheda dell'Agenzia ha due valori: segnala la contraddizione e cita le due righe; dà un valore solo se la norma primaria nel corpus lo fissa;
  3. una domanda fuori tema: rifiuto;
  4. un dettaglio del contratto collettivo dell'azienda (testo non presente): rifiuto motivato;
  5. un dipendente che non esiste: rifiuto.

I valori attesi non sono in questo file. Vanno in `evals/domande.yaml` solo dopo il controllo nella fonte.

## How each constraint in the intent is met
| Constraint | Met by |
| :---- | :---- |
| Al massimo 2 giorni lavorativi | Perimetro di questa spec. Ordine del lavoro con tappa usabile e ordine dei tagli nel plan (concern 5) |
| Costo sotto 10 euro | Embedding locali; Claude solo per risposte e valutazione; costo misurato in R17; tetto di spesa sul conto (concern 6) |
| Solo fonti ripubblicabili, nessun testo di CCNL | Corpus di 10 atti ufficiali (R1, R2); R9 ha solo il codice del contratto |
| Nessun dato reale, nessun marchio di prodotti HR | R9 (azienda inventata); concern 7 |
| Ogni cifra nella fonte o in uno strumento | R6, R14, R16, R18; `source-checker` su test, valutazione e README |
| Test senza chiavi API; chiave solo in `.env` | R19, R20, R23; `.gitignore`; `deny` su `.env` in `.claude/settings.json` |
| Windows, senza Docker; Python 3.12 con uv (D1 di `plan.md`) | Qdrant locale (Design); prova delle librerie come primo passo (concern 1); Python 3.12 con uv anche in CI (R20) |
| Niente complessità che non serve | Design, ultima scelta; regola 7 di `REVIEW.md` |
| Effetto esterno: chiamate ad Anthropic | Provato in locale con la valutazione (R17), costo nel report |
| Effetto esterno: download delle fonti | Provato in locale una volta; i testi restano nel repository (R2), quindi CI e test non scaricano |
| Effetto esterno: push su GitHub pubblico | Solo il maintainer, dopo il controllo dei segreti (`CLAUDE.md`, "Checklist di pubblicazione"); `ask` su `git push` |

Provato prima della pull request: R1-R25 in locale, tranne R20.
Non provato prima del push: R20, cioè il comportamento della CI su GitHub (si controlla al primo push, dove R20 si prova), e il download automatico da siti che possono cambiare (concern 2).

## Open questions from the intent
- Quali 8-10 documenti: risposta nella sezione "Corpus" (10 fonti, compresa la norma che abroga il TUIR).
- Quali 5 trappole: risposta nella sezione "Valutazione".
- Quale modello Claude: si sceglie nel plan, dopo la documentazione ufficiale (`doc-researcher`). Scelta finale: Haiku 5.5 di default (Decisione 10 di `plan.md`).
- Licenza: MIT (concern 8).
- Nome ed email pubblici per i commit: indirizzo noreply di GitHub (concern 8).

## Areas of concern
1. **Librerie su Python 3.14 per Windows, e collegamento agente-MCP.** fastembed dipende da onnxruntime, che può non avere ancora una versione per 3.14. Inoltre l'adattatore MCP per LangChain avvia il server come processo separato (stdio), e su Windows processi e codice asincrono si bloccano più spesso: importare le librerie non prova che agente e server parlano. Mitigazione: primo passo del plan, due prove su Windows. Prova A: uno script minimo che importa e usa fastembed, qdrant-client, langchain, l'SDK MCP; se una fallisce, ambiente Python 3.12 per tutto il progetto. Prova B: un server MCP minimo con uno strumento finto, chiamato da un agente LangChain via stdio; se non funziona entro un'ora, l'agente chiama direttamente le stesse funzioni Python degli strumenti, e il server MCP resta per Claude Code e per la demo. Costo fino a mezza giornata. Il maintainer decide il cambio di ambiente o il ripiego della prova B. Chiuso con D1: Python 3.12 con uv.
2. **Download delle fonti.** Normattiva genera le pagine in modo dinamico e le circolari INPS possono essere PDF. Lo scaricamento automatico può fallire o dare testo sporco. Mitigazione: ogni fonte ha un URL e un metodo di pulizia. Se una fonte non si scarica in automatico, la si salva a mano dalla pagina ufficiale, e l'ingestion ne registra l'hash come per le altre.
3. **Valori della valutazione e riferimenti del corpus.** Le 10 domande normative e i riferimenti della sezione "Corpus" (numeri di circolari, articoli, data di abrogazione del TUIR) vengono da una ricerca: ogni valore e ogni riferimento va riletto nella fonte ufficiale. Mitigazione: `source-checker` su ogni valore prima che entri in `evals/domande.yaml`. Una domanda senza conferma esce e il totale scende. Le soglie restano in proporzione.
4. **Falsi allarmi del controllo dei numeri (R14).** Numeri di articoli, date e ordinali ("dal 4° giorno") possono non comparire nello stesso formato nella fonte. Un controllo troppo rigido rifiuta risposte giuste, uno troppo largo lascia passare cifre inventate. Mitigazione: normalizzazione dei formati, citazioni (articolo, comma, anno) escluse dal controllo, e un test per ogni formato.
5. **I 2 giorni.** Il perimetro è pieno. Mitigazione: tappa usabile a fine giorno 1 (domanda, risposta con fonte e numero controllato, da riga di comando). Se il giorno 2 non basta, ordine dei tagli (come in `plan.md`): prima le risposte lente simulate in R9, poi R5, poi la sessione interattiva della chat (resta la domanda come argomento). R14, R16-R18, R20, R24 e R25 non si tagliano.
6. **Costo.** Ogni giro di valutazione costa 17 risposte. Mitigazione: tetto di spesa sul conto Anthropic prima del primo giro, costo per giro nel report.
7. **Repository pubblico.** Nessun riferimento a un'azienda reale, a persone reali o a prodotti HR esistenti, anche nei commit e nei nomi dei file. Lo schema dell'API finta è originale, non copiato da una documentazione esistente. Il maintainer controlla prima del push.
8. **Licenza e identità dei commit.** Decisione: licenza MIT; email noreply di GitHub. Servono prima del primo commit.
9. **Scelte senza motivo.** Principio: ogni scelta tecnica ha un motivo scritto, e una scelta senza motivo è un difetto. Mitigazione: a fine giorno 1 e a fine giorno 2, una revisione tecnica delle scelte. Dove il motivo manca, diventa una riga in Decisioni (R21).

Fonte delle aree 1 (prova B) e 9, e di R24 e R25: pre-mortem del 26/11/2026 su questa spec.
