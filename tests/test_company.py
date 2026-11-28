"""R9, R10: API finta, errori ripetibili con il seed, ferie minime di legge."""

import pytest

from grounded_payroll_agent.company import FakeCompanyAPI, get_employee, parse_faults


def no_sleep(_s):
    return None


def test_employee_with_legal_minimum_holidays():
    r = get_employee("Anna Esempio", FakeCompanyAPI(faults=""), sleep=no_sleep)
    assert r["found"] and r["codice_contratto"] == "Terziario"
    ferie = r["ferie_minime_di_legge"]
    assert (ferie["valore"], ferie["unita"], ferie["fonte"]) == ("4", "settimane", "dlgs-66-2003")
    assert "quattro settimane" in ferie["frase"]
    assert "contratto collettivo" in ferie["nota"]


def test_lookup_by_id_case_insensitive():
    assert (
        get_employee("d003", FakeCompanyAPI(faults=""), sleep=no_sleep)["dipendente"]["nome"]
        == "Carla Fittizia"
    )


def test_unknown_employee():
    r = get_employee("Mario Inesistente", FakeCompanyAPI(faults=""), sleep=no_sleep)
    assert r == {"found": False, "error": "Dipendente non trovato nell'azienda: Mario Inesistente."}


def test_faults_are_repeatable_with_seed():
    def run():
        api = FakeCompanyAPI(faults="429:0.5,500:0.3", seed=7)
        return [get_employee("D001", api, sleep=no_sleep)["found"] for _ in range(20)]

    first = run()
    assert first == run()
    assert True in first


def test_always_failing_api_gives_readable_error():
    r = get_employee("D001", FakeCompanyAPI(faults="500:1.0", seed=1), sleep=no_sleep)
    assert r["found"] is False
    assert r["error"].startswith("Non ho letto i dati del dipendente 'D001'")
    assert "dopo 3 tentativi" in r["error"]


def test_parse_faults():
    assert parse_faults("429:0.2,500:0.1,slow:0.1") == {"429": 0.2, "500": 0.1, "slow": 0.1}
    with pytest.raises(ValueError):
        parse_faults("404:0.5")


def test_missing_holiday_row_gives_a_readable_error(monkeypatch):
    from grounded_payroll_agent import company

    monkeypatch.setattr(
        company, "get_parameter", lambda name, day: {"rows": [], "error": "Nessun valore alla data."}
    )
    r = get_employee("Anna Esempio", FakeCompanyAPI(faults=""), sleep=no_sleep)
    assert r["found"] is False and r["error"] == "Nessun valore alla data."
