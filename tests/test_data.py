import ipaddress
import json

import pytest
from pydantic import ValidationError

from opslens.fixtures import DATA, load_incidents, load_telemetry
from opslens.schemas import Telemetry


def test_there_are_six_incidents_and_their_services_exist():
    incidents = load_incidents()
    services = load_telemetry().services
    assert len(incidents) == 6
    assert all(i.service_id is None or i.service_id in services for i in incidents.values())


def test_every_evidence_id_is_unique():
    telemetry = load_telemetry()
    ids = [check.evidence_id for check in telemetry.dns.values()]
    for service in telemetry.services.values():
        ids += [service.status.evidence_id, service.alerts.evidence_id]
        ids += [service.dependencies.evidence_id]
        ids += [alert.evidence_id for alert in service.alerts.alerts]
    assert len(ids) == len(set(ids))


def test_hosts_and_addresses_are_reserved_for_documentation():
    telemetry = load_telemetry()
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
