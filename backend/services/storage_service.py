"""
Lightweight JSON persistence for patients and analyses.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from backend.utils import STORAGE_FOLDER


class StorageService:
    """Persist patient and analysis metadata in JSON files."""

    def __init__(self) -> None:
        STORAGE_FOLDER.mkdir(parents=True, exist_ok=True)
        self.patients_path = STORAGE_FOLDER / "patients.json"
        self.analyses_path = STORAGE_FOLDER / "analyses.json"

    def _read_json(self, path: Path) -> list[dict[str, Any]]:
        if not path.exists():
            return []
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []

    def _write_json(self, path: Path, payload: list[dict[str, Any]]) -> None:
        temp_path = path.with_suffix(path.suffix + ".tmp")
        temp_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        temp_path.replace(path)

    def _now(self) -> str:
        return datetime.utcnow().isoformat()

    def _build_patient_id(self) -> str:
        return f"BN-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6].upper()}"

    def _build_analysis_id(self) -> str:
        return f"PT-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6].upper()}"

    def create_or_get_patient(self, patient_data: dict[str, Any]) -> dict[str, Any]:
        patients = self._read_json(self.patients_path)
        name = (patient_data.get("name") or "").strip().lower()
        birth_date = (patient_data.get("birth_date") or "").strip()
        phone = (patient_data.get("phone") or "").strip()

        for patient in patients:
            if (
                patient.get("name", "").strip().lower() == name and
                (patient.get("birth_date") or "").strip() == birth_date and
                (patient.get("phone") or "").strip() == phone
            ):
                patient.update({
                    "name": patient_data.get("name", patient.get("name", "")),
                    "birth_date": birth_date,
                    "age": patient_data.get("age", patient.get("age", "")),
                    "gender": patient_data.get("gender", patient.get("gender", "")),
                    "phone": phone,
                    "address": patient_data.get("address", patient.get("address", "")),
                    "updated_at": self._now()
                })
                self._write_json(self.patients_path, patients)
                return patient

        patient = {
            "patient_id": self._build_patient_id(),
            "name": patient_data.get("name", ""),
            "birth_date": birth_date,
            "age": patient_data.get("age", ""),
            "gender": patient_data.get("gender", ""),
            "phone": phone,
            "address": patient_data.get("address", ""),
            "created_at": self._now(),
            "updated_at": self._now()
        }
        patients.insert(0, patient)
        self._write_json(self.patients_path, patients)
        return patient

    def get_patient(self, patient_id: str) -> dict[str, Any] | None:
        patients = self._read_json(self.patients_path)
        return next((p for p in patients if p.get("patient_id") == patient_id), None)

    def list_patients(self) -> list[dict[str, Any]]:
        patients = self._read_json(self.patients_path)
        analyses = self._read_json(self.analyses_path)
        latest_by_patient: dict[str, dict[str, Any]] = {}
        for analysis in analyses:
            patient_id = analysis.get("patient_id")
            if not patient_id:
                continue
            current = latest_by_patient.get(patient_id)
            if current is None or analysis.get("created_at", "") > current.get("created_at", ""):
                latest_by_patient[patient_id] = analysis

        for patient in patients:
            latest = latest_by_patient.get(patient.get("patient_id", ""))
            if latest:
                patient["last_analysis_at"] = latest.get("created_at", "")
                patient["last_analysis_id"] = latest.get("analysis_id", "")
                patient["last_cavities"] = latest.get("cavities", 0)
        return patients

    def create_analysis(self, analysis_data: dict[str, Any]) -> dict[str, Any]:
        analyses = self._read_json(self.analyses_path)
        analysis = {
            "analysis_id": self._build_analysis_id(),
            "created_at": self._now(),
            **analysis_data
        }
        analyses.insert(0, analysis)
        self._write_json(self.analyses_path, analyses)
        return analysis

    def list_analyses(self, patient_id: str | None = None) -> list[dict[str, Any]]:
        analyses = self._read_json(self.analyses_path)
        if patient_id:
            analyses = [a for a in analyses if a.get("patient_id") == patient_id]
        return analyses

    def update_analysis_report(
        self,
        analysis_id: str,
        report_filename: str,
        report_path: str
    ) -> dict[str, Any] | None:
        analyses = self._read_json(self.analyses_path)
        updated = None
        for analysis in analyses:
            if analysis.get("analysis_id") == analysis_id:
                analysis["report_filename"] = report_filename
                analysis["report_path"] = report_path
                analysis["report_url"] = f"/api/reports/{report_filename}"
                analysis["updated_at"] = self._now()
                updated = analysis
                break
        if updated is not None:
            self._write_json(self.analyses_path, analyses)
        return updated


storage_service = StorageService()
