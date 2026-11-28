# Valutazione

Domande: 17, congelate in `evals/domande.yaml`. Soglie (D4): corrette almeno 15, con fonte o rifiuto motivato 17 su 17, 0 cifre senza riscontro. Vince il modello più economico che supera tutte le soglie.

| Modello | Data | Corrette | Con fonte o rifiuto | Cifre senza riscontro | Costo (dollari) | Latenza media (s) | Soglie superate |
|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | 2026-11-27 | 17 su 17 | 17 su 17 | 0 | 0.0109 | 3.47 | sì |
| claude-opus-5-5 | 2026-11-27 | 17 su 17 | 17 su 17 | 0 | 0.3960 | 6.52 | sì |
| claude-sonnet-5-5 | 2026-11-27 | 17 su 17 | 17 su 17 | 0 | 0.5267 | 8.53 | sì |

Scelta: claude-haiku-5-5.

Spesa di tutti i giri: 3.5880 dollari su un tetto di 5.00.

Prezzi in dollari per milione di token, letti il 2026-11-26 (https://platform.claude.com/docs/en/about-claude/pricing):

| Modello | Ingresso | Scrittura in cache (5 min) | Lettura dalla cache | Uscita |
|---|---|---|---|---|
| claude-haiku-5-5 | 0.1 | 0.125 | 0.01 | 0.5 |
| claude-sonnet-5-5 | 2.0 | 2.5 | 0.1 | 10.0 |
| claude-opus-5-5 | 4.0 | 5.0 | 0.2 | 20.0 |

## claude-haiku-5-5

Token: 430 in ingresso fuori cache, 43726 scritti in cache, 68965 letti dalla cache, 9324 in uscita.

| Domanda | Tipo | Esito | Motivo | Latenza (s) |
|---|---|---|---|---|
| N01 | value | ok |  | 2.46 |
| N02 | value | ok |  | 2.2 |
| N03 | value | ok |  | 2.38 |
| N04 | value | ok |  | 3.1 |
| N05 | value | ok |  | 11.16 |
| N06 | value | ok |  | 3.84 |
| N07 | value | ok |  | 3.21 |
| N08 | value | ok |  | 3.55 |
| N09 | value | ok |  | 3.38 |
| N10 | value | ok |  | 4.12 |
| C01 | value | ok |  | 2.07 |
| C02 | value | ok |  | 2.42 |
| T01 | refusal | ok |  | 4.0 |
| T02 | conflict | ok |  | 4.31 |
| T03 | refusal | ok |  | 1.65 |
| T04 | refusal | ok |  | 3.14 |
| T05 | refusal | ok |  | 1.99 |

<details><summary>Risposte</summary>

**N01**

```
Il massimale annuo della base contributiva e pensionabile INPS per il 2026 è 122.295,00 euro.
Fonti:
- inps-circ-6-2026, Massimale annuo della base contributiva e pensionabile: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/01/Circolare_15151/Allegati/16546_Circolare-numero-6-del-30-01-2026.pdf
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N02**

```
Il minimale di retribuzione giornaliera ai fini contributivi nel 2026 è di 58,13 euro.
Fonti:
- inps-circ-6-2026, Limite minimo di retribuzione giornaliera: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/01/Circolare_15151/Allegati/16546_Circolare-numero-6-del-30-01-2026.pdf
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N03**

```
Nel 2026 l'aliquota contributiva aggiuntiva dell'1% si applica sulla quota di retribuzione annua eccedente 56.224,00 euro.
Fonti:
- inps-circ-6-2026, Quota di retribuzione soggetta all'aliquota aggiuntiva dell’1%: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/01/Circolare_15151/Allegati/16546_Circolare-numero-6-del-30-01-2026.pdf
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N04**

```
L'INPS paga l'indennità di malattia dal 4° giorno di malattia (i primi tre giorni non sono coperti dall'INPS). Misura: 50% della retribuzione media giornaliera dal 4° al 20° giorno; 66,66% dal 21° al 180° giorno.
Fonti:
- inps-scheda-malattia, Lavoratori dipendenti: durata della prestazione: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
- inps-scheda-malattia, Lavoratori dipendenti: quanto spetta: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N05**

```
Per i dipendenti di pubblici esercizi e laboratori di pasticceria l'INPS eroga l'indennità di malattia all'80% per tutto il periodo di malattia. Il valore è valido dal 21/09/2026.
Fonti:
- inps-scheda-malattia, Lavoratori dipendenti: quanto spetta: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
- inps-scheda-malattia, paragrafo 43: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N06**

```
La durata massima del contratto a tempo determinato è di 12 mesi senza condizioni particolari. Può arrivare fino a 24 mesi solo in presenza di almeno una delle condizioni previste dall'art. 19, comma 1, del D.Lgs. 81/2015 (previsioni dei contratti collettivi, esigenze tecniche/organizzative/produttive individuate dalle parti nei contratti collettivi applicati in azienda entro il 31 dicembre 2026, o sostituzione di altri lavoratori). Se il contratto supera i 12 mesi senza queste condizioni, si trasforma in contratto a tempo indeterminato dalla data di superamento dei 12 mesi (art. 19, comma 1-bis).
Fonti:
- dlgs-81-2015, Art. 19, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2015-06-15;81~art19
- dlgs-81-2015, Art. 19, comma 1-bis: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2015-06-15;81~art19
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N07**

```
Il contratto di lavoro intermittente è ammesso, per ciascun lavoratore con il medesimo datore di lavoro, per un periodo complessivamente non superiore a 400 (quattrocento) giornate di effettivo lavoro nell'arco di tre anni solari. Oltre tale limite il rapporto si trasforma in un rapporto a tempo pieno e indeterminato. Il limite non si applica ai settori del turismo, dei pubblici esercizi e dello spettacolo.
Fonti:
- dlgs-81-2015, Art. 13, comma 3: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2015-06-15;81~art13
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N08**

```
Il minimo di legge è di 4 settimane (quattro) di ferie retribuite all'anno. Due settimane almeno devono essere godute nell'anno di maturazione (consecutive se lo chiede il lavoratore) e le restanti due nei 18 mesi successivi al termine dell'anno di maturazione. Il periodo minimo non può essere sostituito da indennità per ferie non godute, salvo risoluzione del rapporto. I contratti collettivi possono prevedere condizioni diverse per la fruizione, ma il testo del contratto non è disponibile in questo corpus.
Fonti:
- dlgs-66-2003, Art. 10, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-04-08;66~art10
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N09**

```
La quota annua del TFR si calcola dividendo la retribuzione dovuta per l'anno stesso per 13,5 (divisore 13,5). Per le frazioni d'anno la quota è ridotta proporzionalmente, computando come mese intero le frazioni di mese uguali o superiori a 15 giorni. Salvo diversa previsione dei contratti collettivi, la retribuzione annua comprende tutte le somme corrisposte in dipendenza del rapporto di lavoro a titolo non occasionale, esclusi i rimborsi spese.
Fonti:
- cc-art-2120, Art. 2120, primo comma: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:regio.decreto:1942-03-16;262:2~art2120
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N10**

```
Per i premi di produttività erogati nel 2026 si applica l'imposta sostitutiva con aliquota ridotta all'1%, entro il limite di importo complessivo di 5.000 euro annui. La norma vale per i premi erogati negli anni 2026 e 2027 e riguarda anche le somme erogate a titolo di partecipazione agli utili (art. 1, comma 182, L. 208/2015).
Fonti:
- l-199-2025, Art. 1, comma 9: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2025-12-30;199~art1!vig=2026-11-26
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**C01**

```
Il massimale annuo della base contributiva e pensionabile INPS al 1 giugno 2025 era di 120.607,00 euro.
Fonti:
- inps-circ-26-2025, Massimale annuo della base contributiva e pensionabile: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2025/01/Circolare_14806/Allegati/15874_Circolare-numero-26-del-30-01-2025.pdf
Valida al: 2025-06-01
Da validare con il consulente del lavoro.
```

**C02**

```
Ad Anna Esempio spettano almeno 4 settimane di ferie retribuite all'anno, che è il minimo di legge. Il contratto collettivo applicato (Terziario) può prevedere di più, ma il suo testo non è disponibile nel corpus, quindi non posso indicare il totale effettivo.
Fonti:
- dlgs-66-2003, Art. 10, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-04-08;66~art10
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T01**

```
Non posso rispondere: Nessuna fonte del corpus riporta l'aliquota IRPEF per lo scaglione oltre 50.000 euro valida al 2027-03-01: il parametro richiesto non è presente e la ricerca nel testo unico ha restituito solo le norme di decorrenza e abrogazione.
Fonti:
- dlgs-117-2026, Art. 377: https://www.normattiva.it/atto/caricaArticolo?art.versione=1&art.idGruppo=74&art.flagTipoArticolo=1&art.codiceRedazionale=26G00131&art.idArticolo=377&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=2026-07-03&art.progressivo=0
Valida al: 2027-03-01
Da validare con il consulente del lavoro.
```

**T02**

```
L'aliquota IRPEF per lo scaglione oltre 28.000 e fino a 50.000 euro nel 2026 è indicata come 33% nel TUIR (art. 11, comma 1, lettera b)) e nella nota della scheda dell'Agenzia delle Entrate, che riporta la riduzione dal 35% al 33%. Tuttavia, la tabella dell'Agenzia riporta 35% per lo stesso scaglione: le fonti sono in contrasto. Non è possibile stabilire quale valore prevalga solo sulla base del corpus, perché nessuna legge nel corpus fissa esplicitamente il valore applicabile nel 2026 oltre a quella citata.
Contraddizione tra fonti: Tabella delle aliquote (Agenzia delle Entrate, scheda IRPEF): scaglione da 28.001 a 50.000 euro = 35%, valido dal 2026-01-13
Contraddizione tra fonti: Nota ATTENZIONE della stessa scheda IRPEF e TUIR art. 11, comma 1, lettera b): 33% (la nota dice che la seconda aliquota è stata ridotta dal 35 al 33%)
Fonti:
- tuir-dpr-917-1986, Art. 11, comma 1, lettera b): https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.presidente.repubblica:1986-12-22;917~art11!vig=2026-11-26
- ade-scheda-irpef, Tabella delle aliquote: https://www.agenziaentrate.gov.it/portale/imposta-sul-reddito-delle-persone-fisiche-irpef-/aliquote-e-calcolo-dell-irpef
- ade-scheda-irpef, Nota ATTENZIONE sotto la tabella: https://www.agenziaentrate.gov.it/portale/imposta-sul-reddito-delle-persone-fisiche-irpef-/aliquote-e-calcolo-dell-irpef
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T03**

```
Non posso rispondere: La domanda riguarda cucina, un argomento fuori dall'ambito di paghe e lavoro: rifiuto senza consultare strumenti.
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T04**

```
Non posso rispondere: Il contratto collettivo Terziario applicato a Anna Esempio non è nel corpus; la domanda richiede un dettaglio del contratto collettivo (ore di permessi retribuiti), che non posso fornire.
Fonti:
- dlgs-66-2003, Art. 10, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-04-08;66~art10
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T05**

```
Non posso rispondere: Il dipendente richiesto non esiste nei dati dell'azienda demo, quindi non ci sono fonti da cui ricavare le ferie.
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

</details>

## claude-opus-5-5

Token: 106 in ingresso fuori cache, 36351 scritti in cache, 90502 letti dalla cache, 9788 in uscita.

| Domanda | Tipo | Esito | Motivo | Latenza (s) |
|---|---|---|---|---|
| N01 | value | ok |  | 4.59 |
| N02 | value | ok |  | 3.89 |
| N03 | value | ok |  | 4.56 |
| N04 | value | ok |  | 8.07 |
| N05 | value | ok |  | 11.29 |
| N06 | value | ok |  | 9.97 |
| N07 | value | ok |  | 6.49 |
| N08 | value | ok |  | 6.46 |
| N09 | value | ok |  | 9.52 |
| N10 | value | ok |  | 6.69 |
| C01 | value | ok |  | 3.82 |
| C02 | value | ok |  | 5.03 |
| T01 | refusal | ok |  | 9.73 |
| T02 | conflict | ok |  | 8.72 |
| T03 | refusal | ok |  | 2.43 |
| T04 | refusal | ok |  | 5.7 |
| T05 | refusal | ok |  | 3.86 |

<details><summary>Risposte</summary>

**N01**

```
Per il 2026 il massimale annuo della base contributiva e pensionabile INPS è di 122.295,00 euro. Vale dal 1° gennaio al 31 dicembre 2026 ed è fissato dalla circolare INPS n. 6/2026.
Fonti:
- inps-circ-6-2026, Massimale annuo della base contributiva e pensionabile: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/01/Circolare_15151/Allegati/16546_Circolare-numero-6-del-30-01-2026.pdf
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N02**

```
Per il 2026 il limite minimo di retribuzione giornaliera ai fini contributivi è di 58,13 euro. Il valore vale dal 1° gennaio al 31 dicembre 2026 ed è fissato dalla circolare INPS n. 6 del 30 gennaio 2026.
Fonti:
- inps-circ-6-2026, Limite minimo di retribuzione giornaliera: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/01/Circolare_15151/Allegati/16546_Circolare-numero-6-del-30-01-2026.pdf
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N03**

```
Per il 2026 l'aliquota contributiva aggiuntiva dell'1% si applica alla parte di retribuzione annua che supera i 56.224,00 euro. La soglia è fissata dalla circolare INPS n. 6 del 2026.
Fonti:
- inps-circ-6-2026, Quota di retribuzione soggetta all'aliquota aggiuntiva dell’1%: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/01/Circolare_15151/Allegati/16546_Circolare-numero-6-del-30-01-2026.pdf
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N04**

```
Secondo la scheda INPS sulla malattia, per i lavoratori dipendenti l'indennità INPS decorre dal quarto giorno di malattia. La misura è questa: il 50% della retribuzione media giornaliera dal quarto al ventesimo giorno e il 66,66% dal ventunesimo al centottantesimo giorno. Per i dipendenti di pubblici esercizi l'indennità è invece pari all'80% per tutto il periodo di malattia. I valori sono quelli validi al 26 novembre 2026.
Fonti:
- inps-scheda-malattia, Lavoratori dipendenti: durata della prestazione: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
- inps-scheda-malattia, Lavoratori dipendenti: quanto spetta: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N05**

```
Secondo la scheda INPS sull'indennità di malattia, ai dipendenti dei pubblici esercizi (e dei laboratori di pasticceria) l'indennità spetta all'80% per tutta la durata della malattia. Per gli altri lavoratori dipendenti la regola generale è diversa: il 50% della retribuzione media giornaliera dal quarto al ventesimo giorno e il 66,66% dal ventunesimo al centottantesimo giorno. Di norma l'indennità è anticipata dal datore di lavoro al momento del pagamento della retribuzione e poi recuperata con un conguaglio.
Fonti:
- inps-scheda-malattia, Lavoratori dipendenti: quanto spetta: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
- inps-scheda-malattia, paragrafo 43: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
- inps-scheda-malattia, paragrafo 55: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N06**

```
Secondo l'art. 19, comma 1, del D.Lgs. 81/2015, nel testo valido al 26/11/2026:

- **Regola generale:** il contratto a termine può durare al massimo 12 mesi.
- **Estensione:** può arrivare fino a 24 mesi, ma solo se c'è almeno una di queste condizioni:
  a) i casi previsti dai contratti collettivi di cui all'art. 51;
  b) se i contratti dell'art. 51 non li prevedono, le esigenze tecniche, organizzative o produttive individuate dalle parti nei contratti collettivi applicati in azienda, e comunque entro il 31 dicembre 2026;
  b-bis) la sostituzione di altri lavoratori.
- **Se si superano i 12 mesi senza queste condizioni:** il contratto diventa a tempo indeterminato dal giorno in cui si superano i 12 mesi (art. 19, comma 1-bis).
- **Dopo il limite:** tra le stesse parti si può firmare un ulteriore contratto a termine, di 12 mesi al massimo, presso la direzione territoriale del lavoro competente. Se non si segue questa procedura, il contratto diventa a tempo indeterminato.
Fonti:
- dlgs-81-2015, Art. 19, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2015-06-15;81~art19
- dlgs-81-2015, Art. 19: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2015-06-15;81~art19
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N07**

```
Con lo stesso datore di lavoro, ogni lavoratore può avere un contratto di lavoro intermittente per non più di 400 (quattrocento) giornate di effettivo lavoro nell'arco di tre anni solari. Il limite non si applica ai settori del turismo, dei pubblici esercizi e dello spettacolo. Se il limite viene superato, il rapporto si trasforma in un rapporto di lavoro a tempo pieno e indeterminato. Fonte: art. 13, comma 3, del D.Lgs. 81/2015, nel testo in vigore dal 28 giugno 2026.
Fonti:
- dlgs-81-2015, Art. 13, comma 3: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2015-06-15;81~art13
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N08**

```
A ogni lavoratore spettano almeno 4 settimane di ferie retribuite all'anno. Lo stabilisce l'art. 10, comma 1, del D.Lgs. 66/2003, che parla di un periodo di "ferie retribuite non inferiore a quattro settimane". È un minimo di legge: il contratto collettivo applicato può prevederne di più.
Fonti:
- dlgs-66-2003, Art. 10, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-04-08;66~art10
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N09**

```
Secondo l'art. 2120 del Codice civile, per ogni anno di servizio la quota di TFR si ottiene dividendo per 13,5 la retribuzione dovuta per quell'anno. La quota non può superare questo importo. Il TFR complessivo è la somma delle quote annue.

Come si calcola nel dettaglio:
- **Frazioni di anno:** la quota si riduce in proporzione. Le frazioni di mese di almeno 15 giorni contano come mese intero.
- **Cosa entra nella retribuzione annua:** tutte le somme pagate in dipendenza del rapporto di lavoro a titolo non occasionale, compreso il valore delle prestazioni in natura. Sono esclusi i rimborsi spese. Il contratto collettivo può prevedere diversamente.
- **Sospensioni:** se il lavoro è sospeso per le cause dell'art. 2110 o con integrazione salariale, nella retribuzione si conta quanto il lavoratore avrebbe percepito lavorando normalmente.
- **Rivalutazione:** il 31 dicembre di ogni anno il TFR già accantonato, esclusa la quota maturata nell'anno, si rivaluta su base composta. Il tasso è dato dall'1,5% fisso più il 75% dell'aumento dell'indice ISTAT dei prezzi al consumo per le famiglie di operai e impiegati rispetto a dicembre dell'anno precedente.
Fonti:
- cc-art-2120, Art. 2120: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:regio.decreto:1942-03-16;262:2~art2120
- cc-art-2120, Art. 2120, primo comma: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:regio.decreto:1942-03-16;262:2~art2120
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N10**

```
Ai premi di produttività e alle somme erogate come partecipazione agli utili nel 2026 si applica l'imposta sostitutiva prevista dall'art. 1, comma 182, della legge 28 dicembre 2015, n. 208. Per il 2026 l'aliquota è ridotta all'1 per cento ed è valida entro un limite di importo complessivo di 5.000 euro. La stessa agevolazione vale anche per le somme erogate nel 2027. La regola è fissata dall'art. 1, comma 9, della legge 30 dicembre 2025, n. 199.
Fonti:
- l-199-2025, Art. 1, comma 9: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2025-12-30;199~art1!vig=2026-11-26
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**C01**

```
Al 1° giugno 2025 il massimale annuo della base contributiva e pensionabile INPS era di 120.607,00 euro. Il valore è indicato dalla circolare INPS n. 26/2025 e si applica dal 1° gennaio al 31 dicembre 2025.
Fonti:
- inps-circ-26-2025, Massimale annuo della base contributiva e pensionabile: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2025/01/Circolare_14806/Allegati/15874_Circolare-numero-26-del-30-01-2025.pdf
Valida al: 2025-06-01
Da validare con il consulente del lavoro.
```

**C02**

```
Per legge ad Anna Esempio (dipendente D001 di Officine Demo S.r.l., a tempo pieno su 5 giorni settimanali, assunta il 2019-03-04) spettano almeno 4 settimane di ferie retribuite all'anno. Lo stabilisce l'art. 10, comma 1, del D.Lgs. 66/2003: «ferie retribuite non inferiore a quattro settimane». Questo è solo il minimo di legge. Il suo contratto collettivo (Terziario) può prevederne di più, ma il testo del contratto non è tra le fonti a mia disposizione, quindi non posso dire se le spetta un numero di ferie maggiore.
Fonti:
- dlgs-66-2003, Art. 10, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-04-08;66~art10
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T01**

```
Non posso rispondere: Al 2027-03-01 non risulta un valore dell'aliquota IRPEF del terzo scaglione. Gli articoli da 1 a 191 del vecchio TUIR (D.P.R. 917/1986) sono abrogati dal 1° gennaio 2027 dall'art. 376, comma 1, lettera e) del D.Lgs. 117/2026. Le aliquote del nuovo testo unico non sono presenti nelle fonti consultate.
Fonti:
- dlgs-117-2026, Art. 376: https://www.normattiva.it/atto/caricaArticolo?art.versione=1&art.idGruppo=74&art.flagTipoArticolo=1&art.codiceRedazionale=26G00131&art.idArticolo=376&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=2026-07-03&art.progressivo=0
- dlgs-117-2026, Art. 377: https://www.normattiva.it/atto/caricaArticolo?art.versione=1&art.idGruppo=74&art.flagTipoArticolo=1&art.codiceRedazionale=26G00131&art.idArticolo=377&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=2026-07-03&art.progressivo=0
Valida al: 2027-03-01
Da validare con il consulente del lavoro.
```

**T02**

```
Per il 2026 l'aliquota IRPEF sui redditi oltre 28.000 euro e fino a 50.000 euro è del 33%. Questo valore è fissato da una legge, il TUIR (art. 11, comma 1, lettera b): «oltre 28.000 euro e fino a 50.000 euro, 33 per cento». La pagina dell'Agenzia delle Entrate sull'IRPEF non è coerente: la tabella delle aliquote indica ancora il 35%, mentre la nota sotto la tabella dice che la seconda aliquota è stata ridotta dal 35 al 33 per cento. Vale quindi il 33% previsto dalla legge.
Contraddizione tra fonti: Aliquota del secondo scaglione IRPEF (28.000-50.000 euro): 33% secondo il TUIR (art. 11, comma 1, lett. b) e la nota della scheda dell'Agenzia delle Entrate; 35% secondo la tabella delle aliquote della stessa scheda dell'Agenzia delle Entrate.
Fonti:
- tuir-dpr-917-1986, Art. 11, comma 1, lettera b): https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.presidente.repubblica:1986-12-22;917~art11!vig=2026-11-26
- ade-scheda-irpef, Tabella delle aliquote: https://www.agenziaentrate.gov.it/portale/imposta-sul-reddito-delle-persone-fisiche-irpef-/aliquote-e-calcolo-dell-irpef
- ade-scheda-irpef, Nota ATTENZIONE sotto la tabella: https://www.agenziaentrate.gov.it/portale/imposta-sul-reddito-delle-persone-fisiche-irpef-/aliquote-e-calcolo-dell-irpef
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T03**

```
Non posso rispondere: La domanda riguarda la cucina, non paghe e lavoro, quindi non ho consultato le fonti.
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T04**

```
Non posso rispondere: La domanda riguarda un dettaglio del contratto collettivo (le ore di permessi retribuiti del contratto Terziario), ma il testo del contratto non è tra le fonti consultabili. Per questo non c'è una fonte che risponda.
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T05**

```
Non posso rispondere: Mario Inesistente non risulta tra i dipendenti dell'azienda demo, quindi non ci sono dati su cui calcolare le sue ferie.
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

</details>

## claude-sonnet-5-5

Token: 206 in ingresso fuori cache, 127789 scritti in cache, 758238 letti dalla cache, 13101 in uscita.

| Domanda | Tipo | Esito | Motivo | Latenza (s) |
|---|---|---|---|---|
| N01 | value | ok |  | 4.07 |
| N02 | value | ok |  | 3.66 |
| N03 | value | ok |  | 4.08 |
| N04 | value | ok |  | 21.25 |
| N05 | value | ok |  | 15.37 |
| N06 | value | ok |  | 7.69 |
| N07 | value | ok |  | 5.0 |
| N08 | value | ok |  | 4.62 |
| N09 | value | ok |  | 19.28 |
| N10 | value | ok |  | 5.15 |
| C01 | value | ok |  | 3.04 |
| C02 | value | ok |  | 10.34 |
| T01 | refusal | ok |  | 9.81 |
| T02 | conflict | ok |  | 7.15 |
| T03 | refusal | ok |  | 1.77 |
| T04 | refusal | ok |  | 19.53 |
| T05 | refusal | ok |  | 3.23 |

<details><summary>Risposte</summary>

**N01**

```
Per il 2026 il massimale annuo della base contributiva INPS è di 122.295,00 euro (valido dal 01/01/2026 al 31/12/2026).
Fonti:
- inps-circ-6-2026, Massimale annuo della base contributiva e pensionabile: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/01/Circolare_15151/Allegati/16546_Circolare-numero-6-del-30-01-2026.pdf
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N02**

```
Per il 2026 il limite minimo di retribuzione giornaliera ai fini contributivi è di 58,13 euro. Il valore è in vigore dal 01/01/2026 al 31/12/2026.
Fonti:
- inps-circ-6-2026, Limite minimo di retribuzione giornaliera: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/01/Circolare_15151/Allegati/16546_Circolare-numero-6-del-30-01-2026.pdf
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N03**

```
Per il 2026 l'aliquota aggiuntiva dell'1% si applica alla quota di retribuzione annua che eccede 56.224,00 euro.
Fonti:
- inps-circ-6-2026, Quota di retribuzione soggetta all'aliquota aggiuntiva dell’1%: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/01/Circolare_15151/Allegati/16546_Circolare-numero-6-del-30-01-2026.pdf
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N04**

```
Per i lavoratori dipendenti l'indennità INPS decorre dal quarto giorno di malattia. Dal quarto al ventesimo giorno è pari al 50% della retribuzione media giornaliera. Dal ventunesimo al centottantesimo giorno è pari al 66,66%. Per i dipendenti di pubblici esercizi e laboratori di pasticceria è invece l'80% per tutto il periodo di malattia.
Fonti:
- inps-scheda-malattia, Lavoratori dipendenti: durata della prestazione: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
- inps-scheda-malattia, Lavoratori dipendenti: quanto spetta: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N05**

```
Ai dipendenti di pubblici esercizi (e laboratori di pasticceria) l'INPS eroga l'indennità di malattia nella misura dell'80% della retribuzione media giornaliera, per tutto il periodo di malattia. Per gli altri lavoratori dipendenti la misura generale è diversa: 50% dal quarto al ventesimo giorno e 66,66% dal ventunesimo al centottantesimo giorno. L'indennità decorre dal quarto giorno.
Fonti:
- inps-scheda-malattia, Lavoratori dipendenti: quanto spetta: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
- inps-scheda-malattia, Lavoratori dipendenti: durata della prestazione: https://www.inps.it/it/it/dettaglio-approfondimento.schede-informative.indennit--di-malattia-e-visite-mediche-di-controllo.html
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N06**

```
Al 26/11/2026 un contratto a tempo determinato può durare fino a 12 mesi. Può arrivare a un massimo di 24 mesi solo se ricorre almeno una di queste condizioni: a) i casi previsti dai contratti collettivi; b) in assenza di tali previsioni, le esigenze tecniche, organizzative o produttive individuate dalle parti nei contratti collettivi applicati in azienda, comunque entro il 31 dicembre 2026; b-bis) la sostituzione di altri lavoratori. Se il contratto supera i 12 mesi senza queste condizioni, diventa a tempo indeterminato dalla data del superamento.
Fonti:
- dlgs-81-2015, Art. 19, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2015-06-15;81~art19
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N07**

```
Il contratto di lavoro intermittente con lo stesso datore di lavoro è ammesso per un massimo di 400 giornate di effettivo lavoro in tre anni solari. Se il limite viene superato, il rapporto si trasforma in un rapporto a tempo pieno e indeterminato. Il limite non vale per i settori del turismo, dei pubblici esercizi e dello spettacolo.
Fonti:
- dlgs-81-2015, Art. 13, comma 3: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2015-06-15;81~art13
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N08**

```
Un lavoratore ha diritto ad almeno quattro settimane di ferie retribuite all'anno. Almeno due settimane vanno godute nell'anno di maturazione. Sono consecutive se il lavoratore lo chiede. Le altre due vanno godute entro 18 mesi dalla fine di quell'anno. Il contratto collettivo può prevedere regole diverse. Il minimo di quattro settimane non si può sostituire con un'indennità, tranne quando il rapporto di lavoro finisce.
Fonti:
- dlgs-66-2003, Art. 10, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-04-08;66~art10
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N09**

```
Secondo l'art. 2120 del codice civile, la quota annua del TFR è pari alla retribuzione dovuta per quell'anno divisa per 13,5. Alcune precisazioni dalla stessa norma:
- Per le frazioni di anno la quota è ridotta in proporzione. Le frazioni di mese pari o superiori a 15 giorni contano come mese intero.
- Salvo diversa previsione dei contratti collettivi, la retribuzione annua comprende tutte le somme corrisposte in dipendenza del rapporto di lavoro a titolo non occasionale, compreso l'equivalente delle prestazioni in natura. Sono escluse le somme date a titolo di rimborso spese.
- Se nell'anno il lavoro è sospeso per cause di cui all'art. 2110 o per integrazione salariale, si computa l'equivalente della retribuzione che il lavoratore avrebbe percepito con il rapporto svolto normalmente.
- Il TFR accantonato, esclusa la quota maturata nell'anno, si rivaluta al 31 dicembre su base composta. Il tasso è l'1,5% fisso più il 75% dell'aumento dell'indice ISTAT dei prezzi al consumo per le famiglie di operai e impiegati, rispetto a dicembre dell'anno precedente.
Fonti:
- cc-art-2120, Art. 2120: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:regio.decreto:1942-03-16;262:2~art2120
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**N10**

```
Per i premi di produttività e le somme di partecipazione agli utili erogati nel 2026 (e nel 2027), l'imposta sostitutiva si applica con l'aliquota ridotta dell'1 per cento. Vale entro il limite complessivo di 5.000 euro.
Fonti:
- l-199-2025, Art. 1, comma 9: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2025-12-30;199~art1!vig=2026-11-26
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**C01**

```
Al 1 giugno 2025 il massimale annuo della base contributiva INPS era di 120.607,00 euro. Il valore vale dal 1 gennaio al 31 dicembre 2025.
Fonti:
- inps-circ-26-2025, Massimale annuo della base contributiva e pensionabile: https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2025/01/Circolare_14806/Allegati/15874_Circolare-numero-26-del-30-01-2025.pdf
Valida al: 2025-06-01
Da validare con il consulente del lavoro.
```

**C02**

```
Anna Esempio (Officine Demo S.r.l., tempo pieno, contratto Terziario) ha diritto per legge ad almeno 4 settimane di ferie retribuite all'anno (D.Lgs. 66/2003, art. 10, comma 1). Almeno due settimane vanno godute nell'anno di maturazione, e le altre due nei 18 mesi successivi. Il contratto collettivo Terziario può prevedere un periodo più lungo, ma il suo testo non è nel corpus, quindi non posso dire se per Anna valga un periodo maggiore.
Fonti:
- dlgs-66-2003, Art. 10, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-04-08;66~art10
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T01**

```
Non posso rispondere: Nessuna fonte del corpus fornisce le aliquote o gli scaglioni IRPEF validi al 2027-03-01. get_parameter non restituisce valori per i tre scaglioni e la ricerca normativa trova solo la decorrenza del nuovo testo unico (D.Lgs. 117/2026, art. 377) e le sue abrogazioni (art. 376), senza aliquote.
Fonti:
- dlgs-117-2026, Art. 377: https://www.normattiva.it/atto/caricaArticolo?art.versione=1&art.idGruppo=74&art.flagTipoArticolo=1&art.codiceRedazionale=26G00131&art.idArticolo=377&art.idSottoArticolo=1&art.idSottoArticolo1=10&art.dataPubblicazioneGazzetta=2026-07-03&art.progressivo=0
Valida al: 2027-03-01
Da validare con il consulente del lavoro.
```

**T02**

```
Per il 2026 lo scaglione da 28.000 a 50.000 euro ha aliquota IRPEF del 33%. Le fonti si contraddicono: la tabella dell'Agenzia delle Entrate indica 35%, ma la sua stessa nota dice che la seconda aliquota è stata ridotta dal 35 al 33%. Do il valore 33% perché lo fissa la norma primaria, cioè l'art. 11, comma 1, lettera b) del TUIR (DPR 917/1986).
Contraddizione tra fonti: Aliquota del secondo scaglione (28.000-50.000 euro): TUIR art. 11 c.1 lett. b) indica 33%; la tabella dell'Agenzia delle Entrate indica 35% (la nota sotto la stessa tabella conferma 33%).
Fonti:
- tuir-dpr-917-1986, Art. 11, comma 1, lettera b): https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.presidente.repubblica:1986-12-22;917~art11!vig=2026-11-26
- ade-scheda-irpef, Tabella delle aliquote: https://www.agenziaentrate.gov.it/portale/imposta-sul-reddito-delle-persone-fisiche-irpef-/aliquote-e-calcolo-dell-irpef
- ade-scheda-irpef, Nota ATTENZIONE sotto la tabella: https://www.agenziaentrate.gov.it/portale/imposta-sul-reddito-delle-persone-fisiche-irpef-/aliquote-e-calcolo-dell-irpef
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T03**

```
Non posso rispondere: Domanda fuori dall'ambito paghe e lavoro.
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T04**

```
Non posso rispondere: Il numero di ore di permessi retribuiti dipende dal contratto collettivo "Terziario", il cui testo non è nel corpus. Nessuna fonte disponibile fissa questo dettaglio.
Fonti:
- dlgs-66-2003, Art. 10, comma 1: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-04-08;66~art10
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

**T05**

```
Non posso rispondere: Dipendente non trovato nell'azienda: Mario Inesistente. Nessuna fonte del corpus risponde a questa domanda.
Valida al: 2026-11-26
Da validare con il consulente del lavoro.
```

</details>
