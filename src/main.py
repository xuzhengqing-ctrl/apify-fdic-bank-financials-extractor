from __future__ import annotations

import asyncio
import re
from typing import Any
import httpx
from apify import Actor

INSTITUTIONS_API_URL = "https://banks.data.fdic.gov/api/institutions"
FAILURES_API_URL = "https://banks.data.fdic.gov/api/failures"

INSTITUTION_FIELDS = ",".join([
    "CERT",
    "NAME",
    "ACTIVE",
    "ADDRESS",
    "CITY",
    "STALP",
    "STNAME",
    "ZIP",
    "COUNTY",
    "WEBADDR",
    "BKCLASS",
    "CHARTER",
    "REGAGNT",
    "NAMEHCR",
    "ASSET",
    "DEP",
    "DEPDOM",
    "EQ",
    "NETINC",
    "ROA",
    "ROE",
    "OFFDOM",
    "OFFFOR",
    "ESTYMD",
    "INSDATE",
    "REPDTE",
    "SPECGRPN",
    "CBSA",
    "FED_RSSD",
    "RUNDATE",
    "MUTUAL",
])

BANK_CLASS_LABELS = {
    "N": "National Commercial Bank",
    "SM": "State Commercial Bank (Fed Member)",
    "NM": "State Commercial Bank (Non-Fed Member)",
    "SB": "Savings Bank",
    "SL": "Savings Association",
    "SI": "Stock Savings Bank",
    "OI": "Insured US Branch of Foreign Institution",
    "NC": "Non-Deposit Trust Company",
}


def clean_str(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def to_float_opt(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.strip().replace(",", "").replace("$", "")
        if not cleaned:
            return None
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def to_int_opt(value: Any) -> int | None:
    num = to_float_opt(value)
    return int(round(num)) if num is not None else None


def thousands_to_usd(value: Any) -> int | None:
    num = to_float_opt(value)
    if num is None:
        return None
    return int(round(num * 1000))


def round_opt(value: Any, digits: int = 2) -> float | None:
    num = to_float_opt(value)
    return round(num, digits) if num is not None else None


def normalize_website(raw_url: Any) -> str:
    text = clean_str(raw_url)
    if not text or text.lower() in {"none", "n/a", "null"}:
        return ""
    if not text.startswith(("http://", "https://")):
        text = f"https://{text}"
    return text


def format_address(d: dict[str, Any]) -> str:
    parts = [
        clean_str(d.get("ADDRESS")),
        clean_str(d.get("CITY")),
        clean_str(d.get("STALP")),
        clean_str(d.get("ZIP")),
    ]
    return ", ".join(p for p in parts if p)


def transform_institution(d: dict[str, Any]) -> dict[str, Any]:
    cert = clean_str(d.get("CERT"))
    bkclass = clean_str(d.get("BKCLASS")).upper()
    active_raw = d.get("ACTIVE")
    is_active = str(active_raw) == "1" or active_raw is True

    mutual_raw = d.get("MUTUAL")
    is_mutual = str(mutual_raw).upper() in {"1", "TRUE", "YES", "M"}

    return {
        "dataType": "institution",
        "certNumber": cert,
        "fedRssdId": clean_str(d.get("FED_RSSD")),
        "bankName": clean_str(d.get("NAME")),
        "isActive": is_active,
        "bankClassCode": bkclass,
        "bankClassLabel": BANK_CLASS_LABELS.get(bkclass, bkclass),
        "charterAgency": clean_str(d.get("CHARTER")),
        "regulator": clean_str(d.get("REGAGNT")),
        "specialtyGroup": clean_str(d.get("SPECGRPN")),
        "holdingCompany": clean_str(d.get("NAMEHCR")),
        "isMutual": is_mutual,
        "totalAssetsUsd": thousands_to_usd(d.get("ASSET")),
        "totalDepositsUsd": thousands_to_usd(d.get("DEP")),
        "domesticDepositsUsd": thousands_to_usd(d.get("DEPDOM")),
        "equityCapitalUsd": thousands_to_usd(d.get("EQ")),
        "netIncomeUsd": thousands_to_usd(d.get("NETINC")),
        "roaPct": round_opt(d.get("ROA"), 2),
        "roePct": round_opt(d.get("ROE"), 2),
        "domesticBranches": to_int_opt(d.get("OFFDOM")),
        "foreignBranches": to_int_opt(d.get("OFFFOR")),
        "streetAddress": clean_str(d.get("ADDRESS")),
        "city": clean_str(d.get("CITY")),
        "state": clean_str(d.get("STALP")).upper(),
        "stateName": clean_str(d.get("STNAME")),
        "zipCode": clean_str(d.get("ZIP")),
        "county": clean_str(d.get("COUNTY")),
        "metroArea": clean_str(d.get("CBSA")),
        "fullAddress": format_address(d),
        "websiteUrl": normalize_website(d.get("WEBADDR")),
        "establishedDate": clean_str(d.get("ESTYMD")),
        "insuredDate": clean_str(d.get("INSDATE")),
        "lastReportDate": clean_str(d.get("REPDTE")),
        "dataRunDate": clean_str(d.get("RUNDATE")),
        "fdicProfileUrl": f"https://banks.data.fdic.gov/bankfind-suite/bankfind/details/{cert}" if cert else "",
    }


def transform_failure(d: dict[str, Any]) -> dict[str, Any]:
    cert = clean_str(d.get("CERT"))
    city = clean_str(d.get("CITY"))
    state = clean_str(d.get("PSTALP")).upper()
    city_st = clean_str(d.get("CITYST"))
    if not city and "," in city_st:
        parts = [p.strip() for p in city_st.split(",", 1)]
        city = parts[0]
        if not state and len(parts) > 1:
            state = parts[1].upper()

    bkclass = clean_str(d.get("CHCLASS1")).upper()

    return {
        "dataType": "bank_failure",
        "certNumber": cert,
        "finNumber": clean_str(d.get("FIN")),
        "bankName": clean_str(d.get("NAME")),
        "isActive": False,
        "bankClassCode": bkclass,
        "bankClassLabel": BANK_CLASS_LABELS.get(bkclass, bkclass),
        "regulator": clean_str(d.get("REGAGNT")),
        "city": city,
        "state": state,
        "cityState": city_st,
        "failureDate": clean_str(d.get("FAILDATE")),
        "failureYear": to_int_opt(d.get("FAILYR")),
        "resolutionType": clean_str(d.get("RESTYPE")),
        "resolutionTypeDetail": clean_str(d.get("RESTYPE1")),
        "transactionType": clean_str(d.get("SAVR")),
        "totalAssetsUsd": thousands_to_usd(d.get("QBFASSET")),
        "totalDepositsUsd": thousands_to_usd(d.get("QBFDEP")),
        "estimatedFdicLossUsd": thousands_to_usd(d.get("COST")),
        "netIncomeUsd": None,
        "roaPct": None,
        "domesticBranches": None,
        "websiteUrl": "",
        "fdicProfileUrl": f"https://banks.data.fdic.gov/bankfind-suite/bankfind/details/{cert}" if cert else "",
    }


async def fetch_json_with_retry(
    client: httpx.AsyncClient,
    url: str,
    params: dict[str, Any],
) -> dict[str, Any] | None:
    for attempt in range(1, 4):
        try:
            resp = await client.get(url, params=params)
            if resp.status_code in {429, 500, 502, 503, 504}:
                await asyncio.sleep(1.5 * attempt)
                continue
            resp.raise_for_status()
            payload = resp.json()
            return payload if isinstance(payload, dict) else None
        except Exception as exc:
            if attempt == 3:
                Actor.log.warning(f"FDIC API request failed: {exc}")
                return None
            await asyncio.sleep(1.0 * attempt)
    return None


async def main() -> None:
    async with Actor:
        actor_input = await Actor.get_input() or {}

        data_mode = clean_str(actor_input.get("dataMode")).lower() or "institutions"
        if data_mode not in {"institutions", "failures"}:
            data_mode = "institutions"

        search_term = clean_str(actor_input.get("searchTerm"))
        state = clean_str(actor_input.get("state")).upper()
        active_only = bool(actor_input.get("activeOnly", True))
        bank_class = clean_str(actor_input.get("bankClass")).upper() or "ALL"
        min_assets_m = max(0.0, to_float_opt(actor_input.get("minAssetsMillions")) or 0.0)

        raw_certs = actor_input.get("certNumbers")
        direct_certs: list[str] = []
        seen_certs: set[str] = set()
        if isinstance(raw_certs, list):
            for entry in raw_certs:
                digits = re.sub(r"\D", "", str(entry))
                if digits and digits not in seen_certs:
                    seen_certs.add(digits)
                    direct_certs.append(digits)

        sort_by = clean_str(actor_input.get("sortBy")).upper() or "ASSET"
        valid_inst_sorts = {"ASSET", "DEP", "NETINC", "ROA", "ROE", "OFFDOM", "ESTYMD"}
        if sort_by not in valid_inst_sorts:
            sort_by = "ASSET"

        max_items = max(1, min(to_int_opt(actor_input.get("maxItems")) or 100, 5000))

        filter_parts: list[str] = []
        if direct_certs:
            if len(direct_certs) == 1:
                filter_parts.append(f"CERT:{direct_certs[0]}")
            else:
                filter_parts.append("CERT:(" + " OR ".join(direct_certs) + ")")
        else:
            if data_mode == "institutions":
                if active_only:
                    filter_parts.append("ACTIVE:1")
                if state and len(state) == 2:
                    filter_parts.append(f"STALP:{state}")
                if bank_class != "ALL" and bank_class in {"N", "SM", "NM", "SB", "SL"}:
                    filter_parts.append(f"BKCLASS:{bank_class}")
                if min_assets_m > 0:
                    min_thousands = int(round(min_assets_m * 1000))
                    filter_parts.append(f"ASSET:[{min_thousands} TO *]")
            else:
                if state and len(state) == 2:
                    filter_parts.append(f"PSTALP:{state}")

        api_url = INSTITUTIONS_API_URL if data_mode == "institutions" else FAILURES_API_URL
        api_sort = sort_by if data_mode == "institutions" else ("QBFASSET" if sort_by == "ASSET" else "FAILDATE")

        headers = {
            "User-Agent": "US-FDIC-Bank-Intelligence-Extractor/1.0",
            "Accept": "application/json",
        }

        records: list[dict[str, Any]] = []
        seen_keys: set[str] = set()
        total_available = 0
        page_size = min(500, max_items)
        offset = 0

        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True, headers=headers) as client:
            while len(records) < max_items:
                req_limit = min(page_size, max_items - len(records))
                params: dict[str, Any] = {
                    "sort_by": api_sort,
                    "sort_order": "DESC",
                    "limit": req_limit,
                    "offset": offset,
                    "format": "json",
                }
                if data_mode == "institutions":
                    params["fields"] = INSTITUTION_FIELDS
                if filter_parts:
                    params["filters"] = " AND ".join(filter_parts)
                if search_term:
                    params["search"] = search_term

                payload = await fetch_json_with_retry(client, api_url, params=params)
                if not payload:
                    break

                if offset == 0:
                    meta = payload.get("meta") if isinstance(payload.get("meta"), dict) else {}
                    total_available = to_int_opt(meta.get("total")) or 0

                rows = payload.get("data")
                if not isinstance(rows, list) or not rows:
                    break

                for row in rows:
                    if not isinstance(row, dict):
                        continue
                    data_obj = row.get("data") if isinstance(row.get("data"), dict) else row
                    rec = (
                        transform_institution(data_obj)
                        if data_mode == "institutions"
                        else transform_failure(data_obj)
                    )
                    dedup_key = f"{rec['dataType']}:{rec['certNumber']}:{rec.get('failureDate', '')}:{rec['bankName']}"
                    if dedup_key in seen_keys:
                        continue
                    seen_keys.add(dedup_key)
                    records.append(rec)
                    if len(records) >= max_items:
                        break

                if len(rows) < req_limit:
                    break
                offset += len(rows)
                await asyncio.sleep(0.25)

        chunk_size = 200
        for i in range(0, len(records), chunk_size):
            await Actor.push_data(records[i : i + chunk_size])

        Actor.log.info(
            f"Extraction complete: mode='{data_mode}', total_matches={total_available}, exported={len(records)} FDIC records."
        )
