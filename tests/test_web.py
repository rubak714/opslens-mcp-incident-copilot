import re

import pytest

from opslens import checks, model, reviews, web
from opslens.schemas import Answer, Investigation


@pytest.fixture
def page(monkeypatch, tmp_path):
    monkeypatch.setattr(reviews, "FILE", str(tmp_path / "reviews.db"))
    monkeypatch.setattr(model, "is_ready", lambda: False)
    return web.app.test_client()


def test_every_incident_and_the_results_can_be_opened(page):
    for incident_id in web.DRAFTS | web.HELD_OUT:
        assert page.get(f"/incident/{incident_id}").status_code == 200
    assert page.get("/").status_code == 200
    assert page.get("/results").status_code == 200
    assert page.get("/incident/INC-999").status_code == 404


def test_a_recorded_run_says_that_it_is_recorded(page):
    text = page.get("/incident/HELD-01").text
    assert "Recorded run of a real model" in text
    assert "Live run" not in text


def test_without_a_model_the_live_button_is_off(page):
    assert re.search(r"<button\s+disabled", page.get("/").text)


def test_open_checks_are_shown_as_open(page, monkeypatch):
    def still_open(*_):
        raise NotImplementedError

    monkeypatch.setattr(checks, "valid_citations", still_open)
    monkeypatch.setattr(checks, "severity", still_open)
    text = page.get("/incident/HELD-01").text
    assert "The check is not written yet" in text
    assert "The rule is not written yet" in text


def test_a_failed_citation_check_warns_the_reader(page, monkeypatch):
    monkeypatch.setattr(checks, "valid_citations", lambda *_: False)
    assert "Do not trust this answer" in page.get("/incident/HELD-01").text


def test_text_from_the_model_is_never_run_as_html(page, monkeypatch):
    run = web.RUNS["agent"]["HELD-01"]
    answer = Answer(
        cited_ids=["<script>1</script>"],
        explanation="<script>2</script>",
        cause="dns",
        missing=[],
        next_step="",
    )
    monkeypatch.setitem(web.RUNS["agent"], "HELD-01", run.model_copy(update={"answer": answer}))
    assert "<script>" not in page.get("/incident/HELD-01").text


def test_a_live_run_is_shown_as_live(page, monkeypatch):
    async def scripted(incident) -> Investigation:
        return web.RUNS["agent"]["HELD-01"]

    monkeypatch.setattr(web, "investigate", scripted)
    assert "Live run" in page.post("/incident/HELD-01").text


def test_only_one_live_run_at_a_time(page):
    with web.one_at_a_time:
        assert page.post("/incident/HELD-01").status_code == 409


def test_a_person_can_disagree_and_the_old_opinion_stays_visible(page):
    url = "/incident/HELD-17"
    assert "Nobody has looked at this answer yet" in page.get(url).text
    page.post(f"{url}/review", data={"verdict": "agree", "note": "looks fine"})
    page.post(f"{url}/review", data={"verdict": "disagree", "note": "<b>everything is up</b>"})
    text = page.get(url).text
    assert "Disagrees" in text
    assert "looks fine" in text
    assert "<b>everything" not in text


@pytest.mark.parametrize(
    "data", [{}, {"verdict": "maybe"}, {"verdict": "agree", "note": "x" * 501}]
)
def test_a_review_without_a_clear_verdict_is_refused(page, data):
    assert page.post("/incident/HELD-17/review", data=data).status_code == 400
    assert reviews.load("HELD-17") == []


def test_another_website_cannot_send_a_review(page):
    headers = {"Origin": "https://somewhere.example"}
    data = {"verdict": "agree"}
    assert page.post("/incident/HELD-17/review", data=data, headers=headers).status_code == 403
    own = {"Origin": "http://localhost"}
    assert page.post("/incident/HELD-17/review", data=data, headers=own).status_code == 302
