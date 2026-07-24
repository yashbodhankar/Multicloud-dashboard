from app.application.dto.scan_history_dto import ScanHistoryResponse


def test_scan_history_response_accepts_completed_scan():
    row = ScanHistoryResponse(
        id="scan-1",
        scan_type="s3",
        target="bucket-a",
        requested_by="admin",
        status="completed",
        finding_count=1,
        started_at="2026-07-20T07:10:00+00:00",
        finished_at="2026-07-20T07:10:01+00:00",
    )

    assert row.status == "completed"
    assert row.finding_count == 1
