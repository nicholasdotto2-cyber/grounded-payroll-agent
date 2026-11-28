# Regole della review

Ogni review di questo repository controlla questi punti, in quest'ordine.

1. **Il diff segue `plan.md`.** Ogni file cambiato è nel piano della modifica, in `intent/<modifica>/plan.md`. Un file fuori dal piano è un problema, salvo che `plan.md` sia aggiornato.
2. **Nessun numero senza fonte.** Ogni cifra in risposte di esempio, test, README e prompt esiste nella fonte citata o nell'output di uno strumento del codice.
3. **Nessun segreto.** Niente chiavi, token o file `.env` nel diff.
4. **Solo fonti ripubblicabili.** Nessun testo di CCNL. Nessun dato reale di persone o aziende.
5. **Errori gestiti.** Le chiamate esterne hanno attese crescenti, un limite di tentativi e un messaggio che dice cosa non è stato letto.
6. **Test.** Ogni requisito toccato ha un test che lo prova.
7. **Niente complessità che non serve.** Un livello di astrazione senza un secondo uso reale va tolto.
