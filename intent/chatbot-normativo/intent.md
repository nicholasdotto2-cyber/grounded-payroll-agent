# Intent: chatbot normativo su paghe e lavoro
Autore: Nicholas Dotto.
Status: accepted (26/11/2026). Metodo: playbook AI-native SDLC di Anthropic.

## Problem
Chi usa un software HR e paghe fa domande sulle regole: quanto spetta di ferie, come si calcola il TFR, quale soglia contributiva vale quest'anno. Oggi le risposte hanno tre difetti.

1. Le regole cambiano ogni anno. Soglie e massimali arrivano con le circolari di INPS e Agenzia delle Entrate, e una norma può essere abrogata da una data precisa. Una risposta senza data può essere vera l'anno scorso e falsa oggi.
2. Le fonti si contraddicono. Anche due pagine ufficiali possono dare due valori diversi per la stessa aliquota.
3. Un chatbot generico inventa. Su paghe e contributi un numero inventato è un errore che costa soldi a un'azienda.

Serve un assistente che risponda solo da fonti ufficiali, con la data di validità, e che dica "non lo so" quando la fonte non c'è.

## Proposed outcome
Un repository pubblico, avviabile con un comando, con un chatbot da riga di comando che:

- risponde a domande su paghe e lavoro e cita per ogni risposta la fonte (documento, articolo o paragrafo, link) e la data di validità;
- risponde "alla data X": per default oggi, oppure a una data passata scelta da chi chiede;
- rifiuta con un motivo quando nessuna fonte risponde, e segnala quando due fonti si contraddicono;
- legge i dati di un'azienda inventata tramite un server MCP. Esempio: "quante ferie spettano a questa dipendente?" usa il contratto dichiarato dall'azienda e la norma;
- chiude ogni risposta con "da validare con il consulente del lavoro";
- riprova quando una fonte o l'API dell'azienda risponde con un errore, e se non riesce dice cosa non ha potuto leggere.

La knowledge base ha versioni: ogni versione è un file nel repository, con l'hash di ogni fonte. Un comando confronta le fonti di oggi con l'ultima versione e dice quali sono cambiate.

Chi legge il repository trova nel README i numeri veri di una valutazione con soglie scritte prima, prodotti da uno script, con la data.

Non fa, in questa modifica:
- estrazione automatica dei parametri nuovi con l'LLM e pull request settimanale (sarà una modifica successiva);
- interfaccia web, Docker, chiamate a un'API HR vera;
- consulenza legale. Il README lo dice nella prima riga.

## Affected users and systems
Persone:
- chi fa la domanda: un addetto HR, il titolare di una piccola impresa, un consulente del lavoro;
- chi legge il repository: un tecnico che deve capire in pochi minuti come funziona e quanto è affidabile.

Sistemi:
- fonti pubbliche: Normattiva, circolari di INPS, Agenzia delle Entrate, INAIL;
- API di Anthropic (Claude) per le risposte e la valutazione;
- Qdrant in locale su file, con embedding locali;
- un server MCP e un'API finta dell'azienda inventata (file JSON con errori simulati);
- GitHub: repository pubblico e CI con i test.

## Constraints
- Tempo: al massimo 2 giorni lavorativi.
- Costo: meno di 10 euro in tutto. Le chiamate a Claude servono solo per le risposte e la valutazione.
- Solo fonti ripubblicabili (atti ufficiali). Nessun testo di contratti collettivi (CCNL) nel repository.
- Nessun dato reale di persone o aziende. Nessun nome o marchio di prodotti HR esistenti.
- Ogni cifra in una risposta, in un test o nel README deve esistere nella fonte citata o nell'output di uno strumento del codice. I valori attesi dei test vengono dalla fonte, mai da memoria.
- I test unitari girano senza chiavi API. La chiave di Anthropic sta solo in un file `.env` locale, mai nel codice né nella storia dei commit.
- Ambiente: Windows, senza Docker. Il progetto usa Python 3.12 con uv (D1 di `plan.md`).
- Niente complessità che non serve: un livello di astrazione entra solo se ha un uso reale.

Effetti esterni:
- Chiamate all'API di Anthropic: costano. Si provano in locale, con il costo misurato dalla valutazione.
- Download dalle fonti pubbliche: si provano in locale, con pause tra le richieste.
- Push su GitHub pubblico: visibile a tutti. Lo fa solo il maintainer, dopo un controllo dei segreti in tutta la storia dei commit.

## Open questions
- Quali 8-10 documenti entrano nella knowledge base: risposta nella spec, sezione "Corpus", dopo aver letto le fonti.
- Quali 5 domande trappola entrano nella valutazione: risposta nella spec, sezione "Valutazione", ognuna da verificare nella fonte.
- Quale modello Claude esatto: si sceglie nel plan, dopo la documentazione ufficiale. Scelta finale: tre modelli confrontati nella valutazione, Haiku 5.5 di default (Decisione 10 di `plan.md`).
- Licenza: MIT. Email dei commit: indirizzo noreply di GitHub.
