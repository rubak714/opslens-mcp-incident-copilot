import ipaddress
import json

import pytest
from pydantic import ValidationError

from opslens.fixtures import DATA, EVALS, load_incidents, load_telemetry
from opslens.schemas import Telemetry


def test_there_are_six_incidents_and_their_services_exist():
    incidents = load_incidents()
    services = load_telemetry().services
    assert len(incidents) == 6
    assert all(i.service_id is None or i.service_id in services for i in incidents.values())


def evidence_ids(telemetry):
    ids = [check.evidence_id for check in telemetry.dns.values()]
    for service in telemetry.services.values():
        ids += [service.status.evidence_id, service.alerts.evidence_id]
        ids += [service.dependencies.evidence_id]
        ids += [alert.evidence_id for alert in service.alerts.alerts]
    return ids


@pytest.mark.parametrize("folder", [DATA, EVALS])
def test_every_evidence_id_is_unique(folder):
    ids = evidence_ids(load_telemetry(folder))
    assert len(ids) == len(set(ids))


def test_the_answer_key_fits_the_held_out_incidents():
    answers = json.loads((EVALS / "answers.json").read_text(encoding="utf-8"))
    incidents = load_incidents(EVALS)
    ids = evidence_ids(load_telemetry(EVALS))
    assert len(incidents) == 20
    assert [answer["incident_id"] for answer in answers] == list(incidents)
    assert all(i in ids for answer in answers for group in answer["deciding"] for i in group)


@pytest.mark.parametrize("folder", [DATA, EVALS])
def test_hosts_and_addresses_are_reserved_for_documentation(folder):
    telemetry = load_telemetry(folder)
    assert {service.status.host for service in telemetry.services.values()} == set(telemetry.dns)
    for host, check in telemetry.dns.items():
        assert host.endswith(".example")
        for address in check.addresses:
            assert ipaddress.ip_address(address) in ipaddress.ip_network("192.0.2.0/24")


@pytest.mark.parametrize("change", [{"state": "broken"}, {"observed_at": "today"}, {"extra": 1}])
def test_a_malformed_record_is_refused(change):
    data = json.loads((DATA / "telemetry.json").read_text(encoding="utf-8"))
    data["services"]["payroll-portal"]["status"] |= change
    with pytest.raises(ValidationError):
        Telemetry.model_validate(data)
