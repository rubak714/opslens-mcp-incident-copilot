import pytest

from opslens.fixtures import load_telemetry
from opslens.runbooks import load_runbooks, search


@pytest.fixture
def runbooks():
    return load_runbooks()


def test_each_runbook_has_exactly_one_current_version(runbooks):
    ids = {runbook.runbook_id for runbook in runbooks}
    current = [runbook.runbook_id for runbook in runbooks if runbook.status == "current"]
    assert sorted(current) == sorted(ids)


def test_a_citation_names_runbook_version_and_section(runbooks):
    citations = [section.citation for runbook in runbooks for section in runbook.sections]
    assert "RB-CERT-01@v2#3" in citations
    assert len(citations) == len(set(citations))


def test_every_runbook_has_the_same_three_sections(runbooks):
    for runbook in runbooks:
        assert [s.heading for s in runbook.sections] == ["Symptoms", "Safe checks", "Hand over"]


def test_search_finds_the_current_version_and_never_the_retired_one(runbooks):
    found = search("The browser shows a certificate warning", runbooks)
    versions = [m.version for m in found.matches if m.runbook_id == "RB-CERT-01"]
    assert versions == [2]


@pytest.mark.parametrize("query", ["", "???", "the printer has a paper jam", "server"])
def test_search_says_no_evidence_instead_of_guessing(runbooks, query):
    found = search(query, runbooks)
    assert found.result == "no_evidence"
    assert found.matches == []


def test_words_about_the_monitoring_page_are_not_a_symptom(runbooks):
    # This sentence once found the CPU runbook, because both spoke about what "monitoring shows".
    query = "The monitoring page shows it in red, but I can still open my files"
    assert search(query, runbooks).result == "no_evidence"


def test_runbooks_do_not_name_the_fictional_services(runbooks):
    # A runbook that names the broken service would give the answer away.
    text = " ".join(s.text for r in runbooks for s in r.sections).lower()
    for service_id, service in load_telemetry().services.items():
        assert service_id not in text and service.status.host not in text
