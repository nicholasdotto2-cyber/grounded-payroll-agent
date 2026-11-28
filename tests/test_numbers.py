"""R14, D3: normalizzazione dei formati, esclusioni e falsi allarmi."""

import pytest

from grounded_payroll_agent.numbers import cardinal_word, check_numbers, extract_numbers, ordinal_word

SOURCE = (
    "Anno 2026 Euro Massimale annuo della base contributiva 122.295,00. "
    "l'aliquota aggiuntiva dell’1% deve essere applicata. 66,66% dal ventunesimo al centottantesimo giorno. "
    "decorre dal quarto giorno. ferie retribuite non inferiore a quattro settimane. divisa per 13,5. "
    "non superiore a quattrocento giornate. entro il limite di importo complessivo di 5.000 euro"
)


@pytest.mark.parametrize(
    "answer",
    [
        "Il massimale 2026 è 122.295,00 euro.",
        "Il massimale è di 122295 euro.",
        "Il massimale è 122.295 euro.",
        "Si applica l'1% oltre la soglia.",
        "Dal 21° al 180° giorno l'indennità è il 66,66%.",
        "L'indennità decorre dal 4° giorno.",
        "Spettano almeno 4 settimane di ferie.",
        "La retribuzione si divide per 13,5.",
        "Il limite è di 400 giornate.",
        "Il limite è 5.000 euro.",
    ],
)
def test_supported_numbers_pass(answer):
    result = check_numbers(answer, [SOURCE])
    assert result["ok"], result


@pytest.mark.parametrize(
    "answer",
    [
        "Il massimale è 122.300,00 euro.",
        "Si applica il 2% oltre la soglia.",
        "Spettano almeno 5 settimane di ferie.",
        "L'indennità è il 66,67%.",
    ],
)
def test_unsupported_numbers_fail(answer):
    assert not check_numbers(answer, [SOURCE])["ok"]


@pytest.mark.parametrize(
    "text",
    [
        "Dal 1/1/2027 la norma è abrogata.",
        "Dal 2027-01-01 la norma è abrogata.",
        "Dal 1 gennaio 2027 la norma è abrogata.",
        "Dal 1° gennaio 2027 la norma è abrogata.",
        "Nel 2026 vale la regola.",
        "Lo dice l'art. 10 del D.Lgs. 66/2003.",
        "Art. 1, comma 9 della legge.",
        "Vedi c. 9 e la circolare n. 6/2026.",
        "D.Lgs. 81/2015, artt. 13 e 19.",
    ],
)
def test_excluded_formats_are_not_checked(text):
    assert extract_numbers(text) == []


def test_extract_normalizes_formats():
    assert [v for _, v in extract_numbers("122.295,00 euro, 58,13 euro, 1%, 4°")] == [
        122295.0,
        58.13,
        1.0,
        4.0,
    ]


@pytest.mark.parametrize(
    ("n", "card", "ordi"),
    [
        (4, "quattro", "quarto"),
        (12, "dodici", "dodicesimo"),
        (21, "ventuno", "ventunesimo"),
        (24, "ventiquattro", "ventiquattresimo"),
        (180, "centottanta", "centottantesimo"),
        (400, "quattrocento", "quattrocentesimo"),
        (23, "ventitre", "ventitreesimo"),
    ],
)
def test_number_words(n, card, ordi):
    assert cardinal_word(n) == card and ordinal_word(n) == ordi


def test_numbers_after_a_newline_in_json_tool_output():
    """Gli strumenti MCP restituiscono JSON: un a capo diventa \\n e la cifra dopo non va persa."""
    import json

    evidence = json.dumps({"results": [{"text": "nella misura del:\n50% e poi\n66,66%"}]}, ensure_ascii=False)
    assert check_numbers("50% e 66,66%", [evidence])["ok"]


@pytest.mark.parametrize(
    ("answer", "ok"),
    [
        ("Secondo l'art. 10, 8 settimane di ferie.", False),
        ("Secondo l'art. 10, 4 settimane di ferie.", True),
        ("Lo dicono gli artt. 13 e 19, 8 settimane.", False),
        ("Al comma 1, 8 settimane.", False),
    ],
)
def test_number_after_a_law_reference_is_checked(answer, ok):
    """Regressione: la cifra dopo 'art. 10,' non va assorbita nel riferimento."""
    assert check_numbers(answer, [SOURCE])["ok"] is ok


def test_tool_metadata_is_not_evidence():
    """Regressione: date, URL e punteggi dell'output degli strumenti non sono prove."""
    import json

    evidence = json.dumps(
        {
            "date": "2026-11-26",
            "results": [
                {
                    "url": "https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-04-08;66~art10",
                    "title": "D.Lgs. 8 aprile 2003, n. 66 (art. 10)",
                    "ref": "Art. 10",
                    "valid_from": "2004-09-01",
                    "valid_to": "2026-12-31",
                    "score": 0.031,
                    "text": "non inferiore a quattro settimane",
                }
            ],
        }
    )
    assert check_numbers("Spettano 4 settimane.", [evidence])["ok"]
    assert not check_numbers("Spettano 31 giorni.", [evidence])["ok"]
    assert not check_numbers("Spettano 8 settimane.", [evidence])["ok"]


@pytest.mark.parametrize("answer", ["Il limite è 2000 euro.", "Il limite è 2050 €.", "Servono 1990 giorni."])
def test_year_like_amount_with_unit_is_checked(answer):
    """Regressione: un numero tra 1900 e 2099 con un'unità è un importo, non un anno."""
    assert not check_numbers(answer, [SOURCE])["ok"]


@pytest.mark.parametrize(
    "text",
    [
        "Vale dal 01-01-2025 al 31-12-2025.",
        "Vale dal 28.06.2026.",
        "Vale dal 1/1 al 31/12.",
    ],
)
def test_more_date_formats_are_not_checked(text):
    """D3: anche GG-MM-AAAA, GG.MM.AAAA e GG/MM senza anno sono date, non cifre da controllare."""
    assert extract_numbers(text) == []


def test_amounts_are_not_taken_for_dates():
    assert [v for _, v in extract_numbers("Il limite è 5.000 euro, il massimale 122.295,00.")] == [
        5000.0,
        122295.0,
    ]
