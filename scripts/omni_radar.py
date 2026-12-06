#!/usr/bin/env python3
"""47-Feed 8-Domain Omnichannel Radar, All-Modality AI Leaderboard, Topic Deep-Search & FTS5 Memory (v6.2)."""

from __future__ import annotations

import concurrent.futures
import csv
import gzip
import html
import io
import json
import os
import re
import sqlite3
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

VAULT_ROOT = Path(os.environ["SKILLS_VAULT_DIR"]) if os.environ.get("SKILLS_VAULT_DIR") else Path(__file__).resolve().parent.parent
if not os.environ.get("PYTHONPYCACHEPREFIX") and (VAULT_ROOT.parent / ".cache").exists():
    os.environ["PYTHONPYCACHEPREFIX"] = str(VAULT_ROOT.parent / ".cache" / "pycache")
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

INDEX_DIR = VAULT_ROOT / "index"
HISTORY_DIR = INDEX_DIR / "history"
RADAR_REPORT_PATH = INDEX_DIR / "radar_report.json"
PAPER_RADAR_PATH = INDEX_DIR / "paper_trend_radar.json"
DAILY_BRIEF_PATH = INDEX_DIR / "DAILY_TREND_BRIEF.md"
LEADERBOARD_PATH = INDEX_DIR / "AI_MODEL_LEADERBOARD.md"
FEED_HEALTH_PATH = INDEX_DIR / "feed_health.json"
QUARANTINE_PATH = INDEX_DIR / "quarantine.json"
SYNC_STATE_PATH = INDEX_DIR / "sync_state.json"
TREND_DB_PATH = INDEX_DIR / "radar_history.db"

TOTAL_RADAR_FEEDS = 47
DOMAINS_COUNT = 8
HISTORY_RETENTION_DAYS = 90

BLOCKED_REPO_PATTERNS = (
    "claude-red", "claude-osint", "exploit", "malware",
    "phishing", "keylogger", "ransom",
)

ARXIV_TRACKS: list[tuple[str, str]] = [
    ("Agents / LLM / Reasoning", "cat:cs.AI OR cat:cs.CL OR cat:cs.LG"),
    ("Vision & Medical Imaging", "cat:cs.CV"),
    ("Speech, Audio & Multimodal", "cat:eess.AS OR cat:cs.SD"),
    ("Time-Series & Tabular ML", "cat:stat.ML OR cat:q-fin.ST"),
    ("Robotics & Embodied AI", "cat:cs.RO"),
    ("Cybersecurity & Privacy", "cat:cs.CR"),
    ("Economics & Quant Finance", "cat:econ.GN OR cat:q-fin.RM"),
]

FRAMEWORK_REPOS: tuple[tuple[str, str], ...] = (
    ("vLLM", "vllm-project/vllm"),
    ("Transformers", "huggingface/transformers"),
    ("LangGraph", "langchain-ai/langgraph"),
    ("PydanticAI", "pydantic/pydantic-ai"),
    ("Google GenAI Py", "googleapis/python-genai"),
    ("Ollama", "ollama/ollama"),
    ("uv", "astral-sh/uv"),
    ("DuckDB", "duckdb/duckdb"),
)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_now_iso() -> str:
    return utc_now().replace(microsecond=0).isoformat()


def load_json(path: Path, default: dict) -> dict:
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return dict(default)


def save_json_atomic(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def http_get_text(url: str, accept: str = "application/json", timeout: int = 12) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "antigravity-vault-radar/6.2", "Accept": accept},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        if raw[:2] == b"\x1f\x8b" or "gzip" in (resp.headers.get("Content-Encoding") or "").lower():
            try:
                raw = gzip.decompress(raw)
            except OSError:
                pass
        return raw.decode("utf-8", errors="ignore")


def _clean_text(raw: object, max_len: int = 180) -> str:
    if isinstance(raw, dict):
        raw = raw.get("cdata!") or raw.get("#text") or next(iter(raw.values()), "")
    if not raw:
        return ""
    stripped = re.sub(r"<[^>]+>", " ", html.unescape(str(raw)))
    return " ".join(stripped.split())[:max_len]


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _fetch_rss_feed(url: str, limit: int = 4, timeout: int = 10) -> list[dict]:
    xml_txt = http_get_text(
        url,
        accept="application/rss+xml, application/atom+xml, application/xml, text/xml",
        timeout=timeout,
    )
    root = ET.fromstring(xml_txt)
    entries: list[dict] = []
    nodes = [el for el in root.iter() if _local_tag(el.tag) in {"item", "entry"}]
    for node in nodes:
        title = link = pub = desc = ""
        for child in node:
            t = _local_tag(child.tag)
            if t == "title" and not title:
                title = _clean_text(child.text, 180)
            elif t == "link" and not link:
                href = child.attrib.get("href")
                link = (href or child.text or "").strip()
            elif t in {"pubDate", "published", "updated"} and not pub:
                pub = " ".join((child.text or "").split())[:25]
            elif t in {"description", "summary", "content"} and not desc:
                desc = _clean_text(child.text, 160)
        if title:
            entries.append({"title": title, "url": link, "published": pub, "summary": desc})
        if len(entries) >= limit:
            break
    return entries


# --- Domain 1: ai_rankings (7 feeds) ---

def _fetch_openrouter_models(limit: int = 15) -> list[dict]:
    data = json.loads(http_get_text("https://openrouter.ai/api/v1/models", timeout=12))
    models = sorted(data.get("data", []), key=lambda x: int(x.get("created") or 0), reverse=True)
    out: list[dict] = []
    for m in models[:limit]:
        mid = m.get("id") or ""
        if not mid:
            continue
        ts = int(m.get("created") or 0)
        created_date = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d") if ts > 0 else ""
        pr = m.get("pricing") or {}
        try:
            p_in = round(float(pr.get("prompt") or 0) * 1_000_000, 3)
            p_out = round(float(pr.get("completion") or 0) * 1_000_000, 3)
        except Exception:
            p_in = p_out = 0.0
        out.append({
            "id": mid,
            "name": _clean_text(m.get("name") or mid, 100),
            "created_date": created_date,
            "context_length": int(m.get("context_length") or 0),
            "modality": (m.get("architecture") or {}).get("modality") or "text->text",
            "price_in_1m": p_in,
            "price_out_1m": p_out,
            "url": f"https://openrouter.ai/{mid}",
        })
    return out


def _fetch_swebench_lb() -> dict[str, list[dict]]:
    data = json.loads(http_get_text(
        "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json",
        timeout=12,
    ))
    wanted = {"Verified": 10, "Multilingual": 6, "Multimodal": 6}
    out: dict[str, list[dict]] = {}
    for lb in data.get("leaderboards", []):
        name = lb.get("name") or ""
        if name not in wanted:
            continue
        ranked = sorted(lb.get("results", []), key=lambda r: float(r.get("resolved") or 0), reverse=True)
        out[name] = [
            {
                "name": _clean_text(r.get("name") or "", 90),
                "model": _clean_text(r.get("model_display") or r.get("name") or "", 70),
                "org": _clean_text(r.get("model_org") or r.get("agent_org") or "", 40),
                "resolved": round(float(r.get("resolved") or 0), 2),
                "date": str(r.get("date") or "")[:10],
                "os_model": bool(r.get("os_model")),
            }
            for r in ranked[: wanted[name]]
        ]
    return out


def _fetch_aider_polyglot(limit: int = 10) -> list[dict]:
    yml = http_get_text(
        "https://raw.githubusercontent.com/Aider-AI/aider/main/aider/website/_data/polyglot_leaderboard.yml",
        accept="text/plain",
        timeout=12,
    )
    blocks = re.split(r"(?m)^-\s+dirname:\s*", yml)[1:]
    best: dict[str, dict] = {}
    for blk in blocks:
        m_mod = re.search(r"(?m)^\s*model:\s*(.+)$", blk)
        m_p2 = re.search(r"(?m)^\s*pass_rate_2:\s*([0-9.]+)", blk)
        m_p1 = re.search(r"(?m)^\s*pass_rate_1:\s*([0-9.]+)", blk)
        m_dt = re.search(r"(?m)^\s*date:\s*([0-9-]+)", blk)
        if not m_mod or not m_p2:
            continue
        model = m_mod.group(1).strip().strip("\"'")
        p2 = float(m_p2.group(1))
        p1 = float(m_p1.group(1)) if m_p1 else 0.0
        dt = m_dt.group(1).strip() if m_dt else ""
        if model not in best or p2 > best[model]["pass_rate_2"]:
            best[model] = {"model": model, "pass_rate_2": round(p2, 1), "pass_rate_1": round(p1, 1), "date": dt}
    return sorted(best.values(), key=lambda x: x["pass_rate_2"], reverse=True)[:limit]


def _fetch_evalplus_lb(limit: int = 10) -> list[dict]:
    data = json.loads(http_get_text(
        "https://raw.githubusercontent.com/evalplus/evalplus.github.io/main/results.json",
        timeout=12,
    ))
    rows: list[dict] = []
    for name, info in data.items():
        if not isinstance(info, dict):
            continue
        p1 = info.get("pass@1") or {}
        he = p1.get("humaneval+")
        mb = p1.get("mbpp+")
        vals = [float(v) for v in (he, mb) if isinstance(v, (int, float))]
        if not vals:
            continue
        rows.append({
            "model": name,
            "avg_plus": round(sum(vals) / len(vals), 1),
            "humaneval_plus": round(float(he), 1) if isinstance(he, (int, float)) else None,
            "mbpp_plus": round(float(mb), 1) if isinstance(mb, (int, float)) else None,
            "size_b": info.get("size"),
            "url": info.get("link") or "https://evalplus.github.io/leaderboard.html",
        })
    rows.sort(key=lambda x: x["avg_plus"], reverse=True)
    return rows[:limit]


def _fetch_helm_capabilities(limit: int = 10) -> list[dict]:
    tables = json.loads(http_get_text(
        "https://storage.googleapis.com/crfm-helm-public/capabilities/benchmark_output/releases/v1.0.0/groups/core_scenarios.json",
        timeout=12,
    ))
    if not tables:
        return []
    t0 = tables[0]
    headers = [h.get("value", "") for h in t0.get("header", [])]

    def _pct(val: object) -> float | None:
        if not isinstance(val, (int, float)):
            return None
        v = float(val)
        return round(v * 100.0 if v <= 1.0 else v, 1)

    rows: list[dict] = []
    for r in t0.get("rows", []):
        if len(r) < 2:
            continue
        model = _clean_text(r[0].get("value"), 80)
        mean_score = _pct(r[1].get("value"))
        if not model or mean_score is None:
            continue
        extra: dict[str, float | None] = {}
        for idx, h in enumerate(headers[2:6], start=2):
            if idx < len(r):
                short = h.split(" - ")[0].strip()
                extra[short] = _pct(r[idx].get("value"))
        rows.append({"model": model, "mean_score": mean_score, "metrics": extra})
    rows.sort(key=lambda x: x["mean_score"], reverse=True)
    return rows[:limit]


def _fetch_hf_models(limit: int = 10) -> list[dict]:
    raw = json.loads(http_get_text(
        f"https://huggingface.co/api/models?sort=trendingScore&direction=-1&limit={limit}",
        timeout=10,
    ))
    return [
        {
            "id": m.get("id") or m.get("modelId") or "",
            "pipeline_tag": m.get("pipeline_tag") or "general",
            "likes": int(m.get("likes") or 0),
            "downloads": int(m.get("downloads") or 0),
            "url": f"https://huggingface.co/{m.get('id') or m.get('modelId') or ''}",
        }
        for m in raw if (m.get("id") or m.get("modelId"))
    ][:limit]


def _fetch_hf_datasets(limit: int = 6) -> list[dict]:
    raw = json.loads(http_get_text(
        f"https://huggingface.co/api/datasets?sort=trendingScore&direction=-1&limit={limit}",
        timeout=10,
    ))
    return [
        {
            "id": d.get("id") or "",
            "likes": int(d.get("likes") or 0),
            "downloads": int(d.get("downloads") or 0),
            "url": f"https://huggingface.co/datasets/{d.get('id') or ''}",
        }
        for d in raw if d.get("id")
    ][:limit]


def _fetch_tabarena_lb(limit: int = 10) -> list[dict]:
    raw = http_get_text(
        "https://huggingface.co/spaces/TabArena/leaderboard/raw/main/"
        "data/entrants_models/imputation_no/splits_all/tasks_all/datasets_all/website_leaderboard.csv",
        accept="text/csv,text/plain",
        timeout=12,
    )
    reader = csv.DictReader(io.StringIO(raw))
    out: list[dict] = []
    for row in reader:
        raw_model = (row.get("Model") or "").strip()
        m_link = re.match(r"^\[([^\]]+)\]\(([^)]+)\)$", raw_model)
        model_name = m_link.group(1) if m_link else raw_model
        model_url = m_link.group(2) if m_link else "https://huggingface.co/spaces/TabArena/leaderboard"

        def _col(prefix: str) -> str:
            for k, v in row.items():
                if k and k.startswith(prefix):
                    return (v or "").strip()
            return ""

        try:
            elo = round(float(_col("Elo [") or _col("Elo") or 0), 1)
        except ValueError:
            elo = 0.0
        try:
            score = round(float(_col("Score") or 0), 3)
        except ValueError:
            score = 0.0
        out.append({
            "model": model_name,
            "url": model_url,
            "elo": elo,
            "score": score,
            "train_s": _col("Median Train Time"),
            "pred_s": _col("Median Predict Time"),
            "commercial": _col("Commercial") or "Unknown",
            "license": _clean_text(_col("License"), 65),
            "org": _clean_text(_col("Organization"), 45),
            "type": _clean_text(_col("TypeName"), 35),
        })
        if len(out) >= limit:
            break
    return out


def _fetch_gifteval_ts_lb(limit: int = 10) -> list[dict]:
    raw = http_get_text(
        "https://huggingface.co/spaces/Salesforce/GIFT-Eval/raw/main/results/grouped_results_by_domain.csv",
        accept="text/csv,text/plain",
        timeout=12,
    )
    reader = csv.DictReader(io.StringIO(raw))
    agg: dict[str, dict] = {}
    for row in reader:
        model = (row.get("model") or "").strip()
        if not model:
            continue
        try:
            rk = float(row.get("rank") or "")
        except ValueError:
            continue
        try:
            mape = float(row.get("eval_metrics/MAPE[0.5]") or "")
        except ValueError:
            mape = None
        b = agg.setdefault(model, {"ranks": [], "mapes": []})
        b["ranks"].append(rk)
        if mape is not None and mape < 100.0:
            b["mapes"].append(mape)
    out: list[dict] = []
    for model, b in agg.items():
        if len(b["ranks"]) < 3:
            continue
        mean_rank = round(sum(b["ranks"]) / len(b["ranks"]), 2)
        mean_mape = round(sum(b["mapes"]) / len(b["mapes"]), 3) if b["mapes"] else None
        out.append({
            "model": model,
            "mean_rank": mean_rank,
            "mean_mape": mean_mape,
            "domains_evaluated": len(b["ranks"]),
            "url": "https://huggingface.co/spaces/Salesforce/GIFT-Eval",
        })
    out.sort(key=lambda x: x["mean_rank"])
    return out[:limit]


def _fetch_hf_by_tags(tags: tuple[tuple[str, str], ...], per_tag: int) -> list[dict]:
    def _one(spec: tuple[str, str]) -> list[dict]:
        tag, label = spec
        raw = json.loads(http_get_text(
            f"https://huggingface.co/api/models?pipeline_tag={urllib.parse.quote(tag)}&sort=trendingScore&direction=-1&limit={per_tag}",
            timeout=10,
        ))
        return [
            {
                "id": m.get("id") or m.get("modelId") or "",
                "modality": label,
                "pipeline_tag": tag,
                "likes": int(m.get("likes") or 0),
                "downloads": int(m.get("downloads") or 0),
                "url": f"https://huggingface.co/{m.get('id') or m.get('modelId') or ''}",
            }
            for m in raw if (m.get("id") or m.get("modelId"))
        ][:per_tag]

    out: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(tags)) as ex:
        for chunk in ex.map(_one, tags):
            out.extend(chunk)
    return out


def _fetch_hf_tabular_ts_models() -> list[dict]:
    return _fetch_hf_by_tags(
        (("tabular-classification", "Tabular"), ("time-series-forecasting", "Time-Series")),
        per_tag=4,
    )


def _fetch_hf_audio_embed_vlm_models() -> list[dict]:
    return _fetch_hf_by_tags(
        (
            ("automatic-speech-recognition", "Audio/ASR"),
            ("feature-extraction", "Embeddings"),
            ("image-text-to-text", "Vision-Language"),
        ),
        per_tag=3,
    )


def _fetch_hf_spaces_query(search: str = "", limit: int = 10) -> list[dict]:
    qs = f"search={urllib.parse.quote(search)}&" if search else ""
    raw = json.loads(http_get_text(
        f"https://huggingface.co/api/spaces?{qs}sort=trendingScore&direction=-1&limit={limit}",
        timeout=10,
    ))
    return [
        {
            "id": s.get("id") or "",
            "likes": int(s.get("likes") or 0),
            "trending_score": round(float(s.get("trendingScore") or 0), 1),
            "sdk": s.get("sdk") or "gradio",
            "url": f"https://huggingface.co/spaces/{s.get('id') or ''}",
        }
        for s in raw if s.get("id")
    ][:limit]


# --- Domain 2: ai_labs_releases (6 feeds) ---

def _fetch_framework_releases() -> list[dict]:
    def _one(item: tuple[str, str]) -> dict | None:
        label, repo = item
        try:
            entries = _fetch_rss_feed(f"https://github.com/{repo}/releases.atom", limit=1, timeout=7)
            if entries:
                e = entries[0]
                return {"framework": label, "repo": repo, "release": e["title"], "published": e["published"][:10], "url": e["url"]}
        except Exception:
            return None
        return None

    out: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(_one, FRAMEWORK_REPOS):
            if res:
                out.append(res)
    return out


# --- Domain 3: ai_research (2 feeds) ---

def _fetch_hf_daily(limit: int = 10) -> list[dict]:
    raw = json.loads(http_get_text(f"https://huggingface.co/api/daily_papers?limit={limit}", timeout=10))
    out: list[dict] = []
    for item in raw:
        p = item.get("paper") or {}
        pid = p.get("id") or ""
        title = _clean_text(p.get("title"), 180)
        if not pid or not title:
            continue
        out.append({
            "id": pid,
            "title": title,
            "upvotes": int(p.get("upvotes") or 0),
            "github_repo": p.get("githubRepo") or "",
            "url": f"https://huggingface.co/papers/{pid}",
            "summary": _clean_text(p.get("ai_summary") or p.get("summary"), 170),
        })
    return out


def _fetch_arxiv_tracks(per_track: int = 3) -> dict[str, list[dict]]:
    ns = {"a": "http://www.w3.org/2005/Atom"}
    tracks: dict[str, list[dict]] = {}
    for idx, (label, query) in enumerate(ARXIV_TRACKS):
        if idx > 0:
            time.sleep(0.35)
        url = (
            "https://export.arxiv.org/api/query?search_query="
            + urllib.parse.quote(query)
            + f"&sortBy=submittedDate&sortOrder=descending&max_results={per_track}"
        )
        entries: list[dict] = []
        for attempt in range(2):
            try:
                root = ET.fromstring(http_get_text(url, accept="application/atom+xml", timeout=18))
                for entry in root.findall("a:entry", ns):
                    aid = (entry.findtext("a:id", "", ns) or "").split("/abs/")[-1]
                    title = _clean_text(entry.findtext("a:title", "", ns), 170)
                    pub = (entry.findtext("a:published", "", ns) or "")[:10]
                    summary = _clean_text(entry.findtext("a:summary", "", ns), 160)
                    if title:
                        entries.append({"id": aid, "title": title, "published": pub, "url": f"https://arxiv.org/abs/{aid}", "summary": summary})
                break
            except Exception:
                if attempt == 0:
                    time.sleep(0.8)
        tracks[label] = entries
    return tracks


# --- Domain 4: science_biomed (5 feeds) ---

def _fetch_openalex_hot(limit: int = 6) -> list[dict]:
    since_date = (utc_now() - timedelta(days=60)).strftime("%Y-%m-%d")
    url = (
        f"https://api.openalex.org/works?filter=from_publication_date:{since_date},is_paratext:false"
        f"&sort=cited_by_count:desc&per-page={limit}&select=id,doi,title,publication_date,cited_by_count,primary_location"
    )
    data = json.loads(http_get_text(url, timeout=18))
    return [
        {
            "title": _clean_text(w.get("title"), 180),
            "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "Preprint",
            "date": w.get("publication_date") or "",
            "cited_by": int(w.get("cited_by_count") or 0),
            "url": w.get("doi") or w.get("id") or "",
        }
        for w in data.get("results", []) if w.get("title")
    ][:limit]


def _fetch_europe_pmc(limit: int = 6) -> list[dict]:
    today = utc_now().strftime("%Y-%m-%d")
    since_60d = (utc_now() - timedelta(days=60)).strftime("%Y-%m-%d")
    query = urllib.parse.quote(f"SRC:MED AND FIRST_PDATE:[{since_60d} TO {today}]")
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={query}&sort=CITED+desc&pageSize={limit}&format=json"
    try:
        data = json.loads(http_get_text(url, timeout=6))
        out: list[dict] = []
        for r in (data.get("resultList") or {}).get("result", []):
            pmid = str(r.get("pmid") or r.get("id") or "")
            title = _clean_text(r.get("title"), 180)
            if title:
                out.append({
                    "pmid": pmid, "title": title,
                    "journal": r.get("journalTitle") or "MEDLINE",
                    "pub_date": r.get("firstPublicationDate") or r.get("pubYear") or "",
                    "cited_by": int(r.get("citedByCount") or 0),
                    "url": f"https://europepmc.org/article/MED/{pmid}" if pmid else "https://europepmc.org/",
                })
        if out:
            return out[:limit]
    except Exception:
        pass

    # Fast official NCBI PubMed E-utilities fallback when Europe PMC times out
    es_url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed"
        f"&term=machine+learning+OR+clinical+trial+OR+genomics&retmax={limit}&sort=pub+date&retmode=json"
    )
    es = json.loads(http_get_text(es_url, timeout=10))
    ids = ((es.get("esearchresult") or {}).get("idlist") or [])[:limit]
    if not ids:
        return []
    sum_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id={','.join(ids)}&retmode=json"
    summary = json.loads(http_get_text(sum_url, timeout=10)).get("result") or {}
    fallback: list[dict] = []
    for pmid in ids:
        rec = summary.get(pmid)
        if not isinstance(rec, dict):
            continue
        title = _clean_text(rec.get("title"), 180)
        if title:
            fallback.append({
                "pmid": str(pmid),
                "title": title,
                "journal": rec.get("fulljournalname") or rec.get("source") or "PubMed",
                "pub_date": str(rec.get("pubdate") or "")[:12],
                "cited_by": 0,
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            })
    return fallback[:limit]


def _fetch_biorxiv_medrxiv(per_server: int = 4) -> list[dict]:
    today = utc_now().strftime("%Y-%m-%d")
    since_7d = (utc_now() - timedelta(days=7)).strftime("%Y-%m-%d")
    out: list[dict] = []
    for srv in ("biorxiv", "medrxiv"):
        url = f"https://api.biorxiv.org/details/{srv}/{since_7d}/{today}/0/json"
        data = json.loads(http_get_text(url, timeout=18))
        for item in (data.get("collection") or [])[:per_server]:
            doi = item.get("doi") or ""
            title = _clean_text(item.get("title"), 170)
            if title and doi:
                out.append({
                    "server": srv,
                    "category": item.get("category") or srv,
                    "title": title,
                    "date": item.get("date") or "",
                    "url": f"https://doi.org/{doi}",
                })
    return out


# --- Domain 5: dev_tech, Domain 6: security, Domain 7: global_macro ---

def _fetch_github_hot_tools(limit: int = 8) -> list[dict]:
    since_14d = (utc_now() - timedelta(days=14)).strftime("%Y-%m-%d")
    items: list[dict] = []
    for min_stars in (100, 50):
        q = urllib.parse.quote(f"created:>{since_14d} stars:>{min_stars}")
        data = json.loads(http_get_text(
            f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page={limit + 4}",
            accept="application/vnd.github+json",
            timeout=12,
        ))
        items = data.get("items", [])
        if items:
            break
    out: list[dict] = []
    for r in items:
        fn = r.get("full_name") or ""
        if not fn or any(blk in fn.lower() for blk in BLOCKED_REPO_PATTERNS):
            continue
        out.append({
            "repo": fn,
            "stars": int(r.get("stargazers_count") or 0),
            "language": r.get("language") or "Multi",
            "created_at": (r.get("created_at") or "")[:10],
            "description": _clean_text(r.get("description"), 150),
            "url": r.get("html_url") or f"https://github.com/{fn}",
        })
        if len(out) >= limit:
            break
    return out


def _fetch_hackernews_top(limit: int = 6) -> list[dict]:
    top_ids = json.loads(http_get_text("https://hacker-news.firebaseio.com/v0/topstories.json", timeout=10))[:18]

    def _one(sid: int) -> dict | None:
        try:
            d = json.loads(http_get_text(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json", timeout=7))
            if d and d.get("type") == "story" and d.get("title"):
                return {
                    "title": _clean_text(d["title"], 170),
                    "score": int(d.get("score") or 0),
                    "url": d.get("url") or f"https://news.ycombinator.com/item?id={sid}",
                }
        except Exception:
            return None
        return None

    items: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(_one, top_ids):
            if res:
                items.append(res)
    items.sort(key=lambda x: x["score"], reverse=True)
    return items[:limit]


def _fetch_lobsters_top(limit: int = 5) -> list[dict]:
    raw = json.loads(http_get_text("https://lobste.rs/hottest.json", timeout=10))
    return [
        {
            "title": _clean_text(it.get("title"), 170),
            "score": int(it.get("score") or 0),
            "tags": it.get("tags") or [],
            "url": it.get("url") or it.get("comments_url") or "",
        }
        for it in raw[:limit] if it.get("title")
    ]


def _fetch_cisa_kev(limit: int = 6) -> list[dict]:
    urls = (
        "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
        "https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.json",
    )
    data = None
    last_exc: Exception | None = None
    for url in urls:
        try:
            data = json.loads(http_get_text(url, timeout=14))
            break
        except Exception as exc:
            last_exc = exc
    if data is None:
        raise last_exc or RuntimeError("CISA KEV unavailable")
    vulns = sorted(data.get("vulnerabilities", []), key=lambda v: v.get("dateAdded", ""), reverse=True)[:limit]
    return [
        {
            "cve": v.get("cveID", ""), "vendor": v.get("vendorProject", ""),
            "product": v.get("product", ""), "date_added": v.get("dateAdded", ""),
            "description": _clean_text(v.get("shortDescription"), 160),
        }
        for v in vulns
    ]


def _fetch_worldbank_news(limit: int = 5) -> list[dict]:
    data = json.loads(http_get_text(f"https://search.worldbank.org/api/v2/news?format=json&rows={limit}&os=0", timeout=12))
    docs = data.get("documents") or {}
    out: list[dict] = []
    for val in docs.values():
        if not isinstance(val, dict):
            continue
        title = _clean_text(val.get("title"), 170)
        url = str(val.get("url") or "").strip()
        if title:
            out.append({
                "title": title,
                "url": url,
                "published": str(val.get("lnchdt") or "")[:10],
                "summary": _clean_text(val.get("descr"), 160),
            })
        if len(out) >= limit:
            break
    return out


def _fetch_kaggle_models(limit: int = 12, search: str = "") -> list[dict]:
    qs = f"&search={urllib.parse.quote(search)}" if search else ""
    url = f"https://www.kaggle.com/api/v1/models/list?sortBy=hotness&pageSize={limit}{qs}"
    data = json.loads(http_get_text(url, timeout=18))
    out: list[dict] = []
    for m in (data.get("models") or [])[:limit]:
        ref = m.get("ref") or f"{m.get('author') or ''}/{m.get('slug') or ''}".strip("/")
        title = _clean_text(m.get("title") or m.get("slug") or ref, 160)
        if not ref:
            continue
        out.append({
            "ref": ref,
            "title": title,
            "author": m.get("author") or ref.split("/")[0],
            "votes": int(m.get("voteCountNullable") or m.get("voteCount") or 0),
            "summary": _clean_text(m.get("subtitle"), 150),
            "url": f"https://www.kaggle.com/models/{ref}",
        })
    return out


def _fetch_kaggle_datasets(limit: int = 10, search: str = "") -> list[dict]:
    qs = f"&search={urllib.parse.quote(search)}" if search else ""
    url = f"https://www.kaggle.com/api/v1/datasets/list?sortBy=hottest&page=1{qs}"
    raw = json.loads(http_get_text(url, timeout=12))
    out: list[dict] = []
    for d in (raw if isinstance(raw, list) else [])[:limit]:
        ref = d.get("ref") or f"{d.get('ownerRefNullable') or ''}/{d.get('slug') or ''}".strip("/")
        title = _clean_text(d.get("titleNullable") or d.get("title") or ref, 160)
        if not ref and not title:
            continue
        url_val = d.get("urlNullable") or (f"https://www.kaggle.com/datasets/{ref}" if ref else "")
        out.append({
            "ref": ref,
            "title": title,
            "owner": d.get("ownerNameNullable") or d.get("creatorNameNullable") or (ref.split("/")[0] if "/" in ref else ""),
            "votes": int(d.get("voteCountNullable") or 0),
            "downloads": int(d.get("downloadCountNullable") or 0),
            "license": _clean_text(d.get("licenseNameNullable") or "-", 50),
            "summary": _clean_text(d.get("subtitleNullable"), 140),
            "url": url_val,
        })
    return out


def _fetch_semantic_scholar_papers(
    query: str = "foundation model OR tabular OR agent",
    limit: int = 8,
    recent_only: bool = True,
) -> list[dict]:
    q_enc = urllib.parse.quote(query)
    yr = "&year=2025-" if recent_only else ""
    s2_url = (
        f"https://api.semanticscholar.org/graph/v1/paper/search?query={q_enc}{yr}"
        f"&sort=citationCount:desc&limit={limit}&fields=title,year,citationCount,url,openAccessPdf,tldr"
    )
    try:
        data = json.loads(http_get_text(s2_url, timeout=10))
        out: list[dict] = []
        for p in (data.get("data") or [])[:limit]:
            title = _clean_text(p.get("title"), 180)
            if not title:
                continue
            pdf_url = ((p.get("openAccessPdf") or {}) if isinstance(p.get("openAccessPdf"), dict) else {}).get("url") or ""
            tldr_txt = ((p.get("tldr") or {}) if isinstance(p.get("tldr"), dict) else {}).get("text") or ""
            out.append({
                "title": title,
                "year": p.get("year") or "",
                "cited_by": int(p.get("citationCount") or 0),
                "url": p.get("url") or pdf_url or "",
                "pdf_url": pdf_url,
                "tldr": _clean_text(tldr_txt, 170),
                "source_api": "semantic_scholar",
            })
        if out:
            return out
    except Exception:
        pass
    # Clean OpenAlex fallback if Semantic Scholar throttles (HTTP 429)
    filt = f"&filter=from_publication_date:{(utc_now() - timedelta(days=365)).strftime('%Y-%m-%d')},is_paratext:false" if recent_only else "&filter=is_paratext:false"
    oa_url = (
        f"https://api.openalex.org/works?search={q_enc}{filt}&sort=cited_by_count:desc&per-page={limit}"
        "&select=id,doi,title,publication_year,cited_by_count,primary_location"
    )
    oa = json.loads(http_get_text(oa_url, timeout=12))
    return [
        {
            "title": _clean_text(w.get("title"), 180),
            "year": w.get("publication_year") or "",
            "cited_by": int(w.get("cited_by_count") or 0),
            "url": w.get("doi") or w.get("id") or "",
            "pdf_url": ((w.get("primary_location") or {}).get("pdf_url") or ""),
            "tldr": ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "",
            "source_api": "openalex_fallback",
        }
        for w in oa.get("results", []) if w.get("title")
    ][:limit]


# Registry: (key, domain, display_name, fetcher) -> 47 Feeds across 8 Domains
FEED_SPECS: list[tuple[str, str, str, object]] = [
    # 1. ai_rankings (12) — All-Modality Models & Benchmarks
    ("openrouter_models", "ai_rankings", "OpenRouter Frontier Models", lambda: _fetch_openrouter_models(15)),
    ("swebench_lb", "ai_rankings", "SWE-bench Leaderboards", _fetch_swebench_lb),
    ("aider_polyglot_lb", "ai_rankings", "Aider Polyglot Leaderboard", lambda: _fetch_aider_polyglot(10)),
    ("evalplus_lb", "ai_rankings", "EvalPlus Coding Leaderboard", lambda: _fetch_evalplus_lb(10)),
    ("helm_capabilities", "ai_rankings", "Stanford HELM Capabilities", lambda: _fetch_helm_capabilities(10)),
    ("tabarena_lb", "ai_rankings", "TabArena Tabular Leaderboard", lambda: _fetch_tabarena_lb(10)),
    ("gifteval_ts_lb", "ai_rankings", "Salesforce GIFT-Eval Time-Series", lambda: _fetch_gifteval_ts_lb(10)),
    ("hf_models", "ai_rankings", "Hugging Face Trending Models", lambda: _fetch_hf_models(10)),
    ("hf_tabular_ts_models", "ai_rankings", "HF Trending Tabular & Time-Series Models", _fetch_hf_tabular_ts_models),
    ("hf_audio_embed_vlm_models", "ai_rankings", "HF Trending Audio/Embed/VLM Models", _fetch_hf_audio_embed_vlm_models),
    ("hf_datasets", "ai_rankings", "Hugging Face Trending Datasets", lambda: _fetch_hf_datasets(6)),
    ("hf_trending_leaderboards", "ai_rankings", "Auto-Discovered HF Leaderboards", lambda: _fetch_hf_spaces_query("leaderboard", 10)),
    ("kaggle_models", "ai_rankings", "Kaggle Trending Models", lambda: _fetch_kaggle_models(12)),
    ("kaggle_datasets", "ai_rankings", "Kaggle Hottest Datasets", lambda: _fetch_kaggle_datasets(10)),
    # 2. ai_labs_releases (7)
    ("openai_blog", "ai_labs_releases", "OpenAI News", lambda: _fetch_rss_feed("https://openai.com/news/rss.xml", 4)),
    ("deepmind_blog", "ai_labs_releases", "Google DeepMind Blog", lambda: _fetch_rss_feed("https://blog.google/technology/google-deepmind/rss/", 4)),
    ("google_ai_blog", "ai_labs_releases", "Google AI Blog", lambda: _fetch_rss_feed("https://blog.google/technology/ai/rss/", 4)),
    ("anthropic_blog", "ai_labs_releases", "Anthropic News", lambda: _fetch_rss_feed("https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_news.xml", 4)),
    ("hf_blog", "ai_labs_releases", "Hugging Face Blog", lambda: _fetch_rss_feed("https://huggingface.co/blog/feed.xml", 4)),
    ("hf_trending_spaces", "ai_labs_releases", "HF Viral AI Innovation Spaces", lambda: _fetch_hf_spaces_query("", 10)),
    ("framework_releases", "ai_labs_releases", "AI/Data Framework Releases", _fetch_framework_releases),
    # 3. ai_research (2)
    ("hf_daily", "ai_research", "HF Daily Papers", lambda: _fetch_hf_daily(10)),
    ("arxiv_tracks", "ai_research", "arXiv 7-Track Radar", lambda: _fetch_arxiv_tracks(3)),
    ("semantic_scholar_hot", "ai_research", "Semantic Scholar Top Papers", lambda: _fetch_semantic_scholar_papers(limit=8, recent_only=True)),
    # 4. science_biomed (5)
    ("openalex_hot", "science_biomed", "OpenAlex Fastest-Cited 60d", lambda: _fetch_openalex_hot(6)),
    ("nature_rss", "science_biomed", "Nature Journal", lambda: _fetch_rss_feed("https://www.nature.com/nature.rss", 5)),
    ("science_rss", "science_biomed", "Science (AAAS)", lambda: _fetch_rss_feed("https://www.science.org/action/showFeed?type=etoc&feed=rss&jc=science", 5)),
    ("europe_pmc", "science_biomed", "Europe PMC / PubMed", lambda: _fetch_europe_pmc(6)),
    ("biorxiv_medrxiv", "science_biomed", "bioRxiv & medRxiv Preprints", lambda: _fetch_biorxiv_medrxiv(4)),
    # 5. dev_tech (6)
    ("github_tools", "dev_tech", "GitHub Hot New Tools (14d)", lambda: _fetch_github_hot_tools(8)),
    ("techcrunch_ai", "dev_tech", "TechCrunch AI", lambda: _fetch_rss_feed("https://techcrunch.com/category/artificial-intelligence/feed/", 4)),
    ("mit_tech_review", "dev_tech", "MIT Technology Review", lambda: _fetch_rss_feed("https://www.technologyreview.com/feed/", 4)),
    ("ars_technica", "dev_tech", "Ars Technica", lambda: _fetch_rss_feed("https://feeds.arstechnica.com/arstechnica/technology-lab", 4)),
    ("hackernews_top", "dev_tech", "Hacker News Top", lambda: _fetch_hackernews_top(6)),
    ("lobsters_top", "dev_tech", "Lobste.rs Hottest", lambda: _fetch_lobsters_top(5)),
    # 6. security (1)
    ("cisa_kev", "security", "CISA KEV Exploited CVEs", lambda: _fetch_cisa_kev(6)),
    # 7. global_macro (4)
    ("cnbc_business", "global_macro", "CNBC Business", lambda: _fetch_rss_feed("https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10001147", 5)),
    ("bbc_business", "global_macro", "BBC Business", lambda: _fetch_rss_feed("https://feeds.bbci.co.uk/news/business/rss.xml", 4)),
    ("fed_press", "global_macro", "Federal Reserve Press", lambda: _fetch_rss_feed("https://www.federalreserve.gov/feeds/press_all.xml", 4)),
    ("worldbank_news", "global_macro", "World Bank News", lambda: _fetch_worldbank_news(5)),
    # 8. vietnam_all (7)
    ("vnexpress_biz", "vietnam_all", "VnExpress Kinh doanh", lambda: _fetch_rss_feed("https://vnexpress.net/rss/kinh-doanh.rss", 4)),
    ("vnexpress_tech", "vietnam_all", "VnExpress Số hóa", lambda: _fetch_rss_feed("https://vnexpress.net/rss/so-hoa.rss", 4)),
    ("vnexpress_law", "vietnam_all", "VnExpress Pháp luật", lambda: _fetch_rss_feed("https://vnexpress.net/rss/phap-luat.rss", 4)),
    ("tuoitre_biz", "vietnam_all", "Tuổi Trẻ Kinh doanh", lambda: _fetch_rss_feed("https://tuoitre.vn/rss/kinh-doanh.rss", 4)),
    ("tuoitre_tech", "vietnam_all", "Tuổi Trẻ Công nghệ", lambda: _fetch_rss_feed("https://tuoitre.vn/rss/cong-nghe.rss", 4)),
    ("vietnamnet_biz", "vietnam_all", "VietNamNet Kinh doanh", lambda: _fetch_rss_feed("https://vietnamnet.vn/rss/kinh-doanh.rss", 4)),
    ("vietnamnet_law", "vietnam_all", "VietNamNet Pháp luật", lambda: _fetch_rss_feed("https://vietnamnet.vn/rss/phap-luat.rss", 4)),
]


def _item_count(payload: object) -> int:
    if isinstance(payload, list):
        return len(payload)
    if isinstance(payload, dict):
        return sum(len(v) for v in payload.values() if isinstance(v, list))
    return 0


def _update_feed_health(telemetry: list[dict]) -> dict:
    prev = load_json(FEED_HEALTH_PATH, {"feeds": {}})
    prev_feeds = prev.get("feeds", {}) if isinstance(prev.get("feeds"), dict) else {}
    now_iso = utc_now_iso()
    new_feeds: dict[str, dict] = {}
    for row in telemetry:
        key = row["key"]
        old = prev_feeds.get(key) or {}
        if row["ok"]:
            fails = 0
            status = "SLOW" if row["latency_ms"] > 6000 else "HEALTHY"
            last_ok = now_iso
            last_err = ""
        else:
            fails = int(old.get("consecutive_failures") or 0) + 1
            status = "DEAD" if fails >= 3 else "DEGRADED"
            last_ok = old.get("last_ok") or ""
            last_err = row["error"]
        new_feeds[key] = {
            "domain": row["domain"], "label": row["label"], "status": status,
            "items_count": row["count"], "latency_ms": row["latency_ms"],
            "consecutive_failures": fails, "last_ok": last_ok, "last_error": last_err,
        }
    out = {"updated_at": now_iso, "total_feeds": len(new_feeds), "feeds": new_feeds}
    save_json_atomic(FEED_HEALTH_PATH, out)
    return out


def _collect_trend_records(data: dict) -> list[tuple[str, str, str, str, str, str, str, str]]:
    today = (data.get("fetched_at") or utc_now_iso())[:10]
    rows: list[tuple[str, str, str, str, str, str, str, str]] = []
    seen: set[str] = set()

    def _add(url: str, domain: str, source: str, cat: str, title: str, summary: str, meta: dict | None = None) -> None:
        t = " ".join((title or "").split())
        if not t:
            return
        u = (url or "").strip() or f"urn:radar:{domain}:{source}:{abs(hash(t))}"
        if u in seen:
            return
        seen.add(u)
        rows.append((u, today, domain, source, cat, t, " ".join((summary or "").split())[:220], json.dumps(meta or {}, ensure_ascii=False)))

    for m in data.get("openrouter_models", []):
        _add(m.get("url", ""), "ai_rankings", "OpenRouter", "frontier_model", m.get("id", ""),
             f"{m.get('modality')} | ctx={m.get('context_length')} | USD {m.get('price_in_1m')}/{m.get('price_out_1m')}/1M | {m.get('created_date')}")
    for track, items in (data.get("swebench_lb") or {}).items():
        for r in items:
            _add(f"urn:swebench:{track}:{r.get('name')}", "ai_rankings", f"SWE-bench {track}", "coding_benchmark",
                 f"{r.get('model')} ({r.get('org')}) — {r.get('resolved')}% on SWE-bench {track}",
                 f"system={r.get('name')} date={r.get('date')} os={r.get('os_model')}")
    for r in data.get("aider_polyglot_lb", []):
        _add(f"urn:aider:{r.get('model')}", "ai_rankings", "Aider Polyglot", "coding_benchmark",
             f"{r.get('model')} — {r.get('pass_rate_2')}% Aider Polyglot", f"pass1={r.get('pass_rate_1')}% date={r.get('date')}")
    for r in data.get("evalplus_lb", []):
        _add(r.get("url", ""), "ai_rankings", "EvalPlus", "coding_benchmark",
             f"{r.get('model')} — EvalPlus Avg {r.get('avg_plus')}%", f"HE+={r.get('humaneval_plus')}% MBPP+={r.get('mbpp_plus')}%")
    for r in data.get("helm_capabilities", []):
        _add(f"urn:helm:{r.get('model')}", "ai_rankings", "Stanford HELM", "general_benchmark",
             f"{r.get('model')} — HELM Mean {r.get('mean_score')}%", json.dumps(r.get("metrics") or {}))
    for m in data.get("hf_models", []):
        _add(m.get("url", ""), "ai_rankings", "HF Trending Models", "open_weights", m.get("id", ""),
             f"task={m.get('pipeline_tag')} likes={m.get('likes')} dl={m.get('downloads')}")
    for d in data.get("hf_datasets", []):
        _add(d.get("url", ""), "ai_rankings", "HF Trending Datasets", "datasets", d.get("id", ""),
             f"likes={d.get('likes')} dl={d.get('downloads')}")
    for r in data.get("tabarena_lb", []):
        _add(r.get("url", ""), "ai_rankings", "TabArena", "tabular_benchmark",
             f"{r.get('model')} ({r.get('org')}) — Elo {r.get('elo')}",
             f"score={r.get('score')} commercial={r.get('commercial')} license={r.get('license')}")
    for r in data.get("gifteval_ts_lb", []):
        _add(f"urn:gifteval:{r.get('model')}", "ai_rankings", "GIFT-Eval", "timeseries_benchmark",
             f"{r.get('model')} — MeanRank {r.get('mean_rank')}",
             f"mean_mape={r.get('mean_mape')} domains={r.get('domains_evaluated')}")
    for m in data.get("hf_tabular_ts_models", []) + data.get("hf_audio_embed_vlm_models", []):
        _add(m.get("url", ""), "ai_rankings", f"HF {m.get('modality')}", "modality_models",
             m.get("id", ""), f"tag={m.get('pipeline_tag')} likes={m.get('likes')} dl={m.get('downloads')}")
    for s in data.get("hf_trending_leaderboards", []):
        _add(s.get("url", ""), "ai_rankings", "HF Trending Leaderboards", "leaderboard_discovery",
             s.get("id", ""), f"likes={s.get('likes')} trend={s.get('trending_score')} sdk={s.get('sdk')}")
    for s in data.get("hf_trending_spaces", []):
        _add(s.get("url", ""), "ai_labs_releases", "HF Viral Spaces", "ai_demos",
             s.get("id", ""), f"likes={s.get('likes')} trend={s.get('trending_score')} sdk={s.get('sdk')}")
    for rel in data.get("framework_releases", []):
        _add(rel.get("url", ""), "ai_labs_releases", f"Release {rel.get('framework')}", "sdk_release",
             f"{rel.get('framework')} {rel.get('release')}", f"repo={rel.get('repo')} date={rel.get('published')}")
    for key, src in (("openai_blog", "OpenAI"), ("deepmind_blog", "DeepMind"), ("google_ai_blog", "Google AI"), ("anthropic_blog", "Anthropic"), ("hf_blog", "Hugging Face Blog")):
        for it in data.get(key, []):
            _add(it.get("url", ""), "ai_labs_releases", src, "ai_lab_blog", it.get("title", ""), it.get("summary", ""))
    for p in data.get("hf_daily", []):
        _add(p.get("url", ""), "ai_research", "HF Daily Papers", "ai_papers", p.get("title", ""), p.get("summary", ""))
    for s in data.get("semantic_scholar_hot", []):
        _add(s.get("url", ""), "ai_research", "Semantic Scholar", "ai_papers", s.get("title", ""), f"year={s.get('year')} cited={s.get('cited_by')} {s.get('tldr', '')}")
    for km in data.get("kaggle_models", []):
        _add(km.get("url", ""), "ai_rankings", "Kaggle Models", "kaggle_model", km.get("title", ""), f"ref={km.get('ref')} votes={km.get('votes')} {km.get('summary', '')}")
    for kd in data.get("kaggle_datasets", []):
        _add(kd.get("url", ""), "ai_rankings", "Kaggle Datasets", "kaggle_dataset", kd.get("title", ""), f"ref={kd.get('ref')} votes={kd.get('votes')} dl={kd.get('downloads')} {kd.get('license', '')}")
    for track, items in (data.get("arxiv_tracks") or {}).items():
        for it in items:
            _add(it.get("url", ""), "ai_research", f"arXiv ({track})", "arxiv", it.get("title", ""), it.get("summary", ""))
    for w in data.get("openalex_hot", []):
        _add(w.get("url", ""), "science_biomed", "OpenAlex", "science_q1", w.get("title", ""), f"{w.get('venue')} cited={w.get('cited_by')}")
    for key, src in (("nature_rss", "Nature"), ("science_rss", "Science AAAS")):
        for it in data.get(key, []):
            _add(it.get("url", ""), "science_biomed", src, "science_q1", it.get("title", ""), it.get("summary", ""))
    for e in data.get("europe_pmc", []):
        _add(e.get("url", ""), "science_biomed", "Europe PMC / PubMed", "biomed", e.get("title", ""), f"{e.get('journal')} cited={e.get('cited_by')}")
    for b in data.get("biorxiv_medrxiv", []):
        _add(b.get("url", ""), "science_biomed", b.get("server", "bioRxiv"), "biomed_preprint", b.get("title", ""), f"{b.get('category')} {b.get('date')}")
    for g in data.get("github_tools", []):
        _add(g.get("url", ""), "dev_tech", "GitHub Hot Tools", "dev_tools", g.get("repo", ""), f"[{g.get('language')}] {g.get('stars')}* {g.get('description')}")
    for key, src in (("techcrunch_ai", "TechCrunch AI"), ("mit_tech_review", "MIT Tech Review"), ("ars_technica", "Ars Technica")):
        for it in data.get(key, []):
            _add(it.get("url", ""), "dev_tech", src, "tech_news", it.get("title", ""), it.get("summary", ""))
    for h in data.get("hackernews_top", []):
        _add(h.get("url", ""), "dev_tech", "Hacker News", "engineering", h.get("title", ""), f"score={h.get('score')}")
    for lb in data.get("lobsters_top", []):
        _add(lb.get("url", ""), "dev_tech", "Lobste.rs", "engineering", lb.get("title", ""), f"score={lb.get('score')} tags={','.join(lb.get('tags', []))}")
    for k in data.get("cisa_kev", []):
        cve = k.get("cve", "")
        _add(f"https://nvd.nist.gov/vuln/detail/{cve}" if cve else "", "security", "CISA KEV", "cve",
             f"{cve}: {k.get('vendor')} {k.get('product')}".strip(), k.get("description", ""))
    for key, src in (("cnbc_business", "CNBC"), ("bbc_business", "BBC Business"), ("fed_press", "US Federal Reserve"), ("worldbank_news", "World Bank")):
        for it in data.get(key, []):
            _add(it.get("url", ""), "global_macro", src, "macro_finance", it.get("title", ""), it.get("summary", ""))
    for key, src, cat in (
        ("vnexpress_biz", "VnExpress KD", "vn_business"), ("vnexpress_tech", "VnExpress Số hóa", "vn_tech"),
        ("vnexpress_law", "VnExpress Pháp luật", "vn_law"), ("tuoitre_biz", "Tuổi Trẻ KD", "vn_business"),
        ("tuoitre_tech", "Tuổi Trẻ CN", "vn_tech"), ("vietnamnet_biz", "VietNamNet KD", "vn_business"),
        ("vietnamnet_law", "VietNamNet Pháp luật", "vn_law"),
    ):
        for it in data.get(key, []):
            _add(it.get("url", ""), "vietnam_all", src, cat, it.get("title", ""), it.get("summary", ""))
    return rows


def _ensure_trend_schema(conn: sqlite3.Connection) -> None:
    cols = {r[1] for r in conn.execute("PRAGMA table_info(trends)").fetchall()}
    if not cols:
        conn.execute(
            "CREATE TABLE trends (url TEXT PRIMARY KEY, fetched_date TEXT, domain TEXT, source TEXT, category TEXT, title TEXT, summary TEXT, meta TEXT)"
        )
        conn.execute(
            "CREATE VIRTUAL TABLE trends_fts USING fts5(url UNINDEXED, fetched_date UNINDEXED, domain, source, category, title, summary, tokenize='unicode61')"
        )
        return
    if "domain" not in cols:
        conn.execute("ALTER TABLE trends ADD COLUMN domain TEXT DEFAULT ''")
        conn.execute("DROP TABLE IF EXISTS trends_fts")
        conn.execute(
            "CREATE VIRTUAL TABLE trends_fts USING fts5(url UNINDEXED, fetched_date UNINDEXED, domain, source, category, title, summary, tokenize='unicode61')"
        )
        conn.execute(
            "INSERT INTO trends_fts(url, fetched_date, domain, source, category, title, summary) "
            "SELECT url, fetched_date, COALESCE(domain,''), source, category, title, summary FROM trends"
        )


def _update_trend_db(data: dict) -> int:
    TREND_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    rows = _collect_trend_records(data)
    cutoff = (utc_now() - timedelta(days=HISTORY_RETENTION_DAYS)).strftime("%Y-%m-%d")
    with sqlite3.connect(TREND_DB_PATH, timeout=10) as conn:
        _ensure_trend_schema(conn)
        for url, fdate, domain, source, cat, title, summary, meta in rows:
            conn.execute(
                "INSERT OR REPLACE INTO trends(url, fetched_date, domain, source, category, title, summary, meta) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (url, fdate, domain, source, cat, title, summary, meta),
            )
            conn.execute("DELETE FROM trends_fts WHERE url = ?", (url,))
            conn.execute(
                "INSERT INTO trends_fts(url, fetched_date, domain, source, category, title, summary) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (url, fdate, domain, source, cat, title, summary),
            )
        conn.execute("DELETE FROM trends WHERE fetched_date < ?", (cutoff,))
        conn.execute("DELETE FROM trends_fts WHERE fetched_date < ?", (cutoff,))
        conn.commit()
        row = conn.execute("SELECT COUNT(*) FROM trends").fetchone()
        return int(row[0]) if row else 0


def _write_leaderboard_md(data: dict) -> None:
    lines: list[str] = [
        f"# Multi-Domain AI Model Ranking & Release Ledger (Updated: {data['fetched_at']})",
        "",
        "> Auto-compiled from `OpenRouter Catalog + SWE-bench + Aider Polyglot + EvalPlus + Stanford HELM + Hugging Face Trending + Official Framework Releases`.",
        "",
        "## 1. Stanford HELM Core Capabilities (Reasoning, Knowledge, Instruction Following)",
        "| Model | Mean % | MMLU-Pro | GPQA | IFEval | WildBench |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in data.get("helm_capabilities", [])[:8]:
        mt = r.get("metrics") or {}
        lines.append(
            f"| {r['model']} | {r['mean_score']} | {mt.get('MMLU-Pro', '-')} | {mt.get('GPQA', '-')} | {mt.get('IFEval', '-')} | {mt.get('WildBench', '-')} |"
        )

    lines += ["", "## 2. SWE-bench Verified (Real-World Software Engineering Agents)", "| Rank | Agent / Model | Org | Resolved % | Date |", "|---:|---|---|---:|---|"]
    for idx, r in enumerate((data.get("swebench_lb") or {}).get("Verified", [])[:8], start=1):
        lines.append(f"| {idx} | {r['name']} | {r['org'] or '-'} | {r['resolved']}% | {r['date']} |")

    lines += ["", "## 3. Aider Polyglot & EvalPlus (Code Editing & Synthesis)", "| Benchmark | Model / System | Score % | Details |", "|---|---|---:|---|"]
    for r in data.get("aider_polyglot_lb", [])[:5]:
        lines.append(f"| Aider Polyglot | {r['model']} | {r['pass_rate_2']}% | pass@1={r['pass_rate_1']}% ({r['date']}) |")
    for r in data.get("evalplus_lb", [])[:5]:
        lines.append(f"| EvalPlus Avg+ | {r['model']} | {r['avg_plus']}% | HE+={r['humaneval_plus']}% / MBPP+={r['mbpp_plus']}% |")

    lines += ["", "## 4. Newest Frontier Models on OpenRouter (Context, Modality, USD/1M Tokens)", "| Model ID | Date | Context | Modality | Price In/Out (USD/1M) |", "|---|---|---:|---|---|"]
    for m in data.get("openrouter_models", [])[:10]:
        lines.append(f"| `{m['id']}` | {m['created_date']} | {m['context_length']:,} | {m['modality']} | `{m['price_in_1m']}` / `{m['price_out_1m']}` |")

    lines += ["", "## 5. Trending Open-Weights Models & Datasets (Hugging Face)", "| Type | Repo ID | Task / Metric | Likes / Downloads |", "|---|---|---|---|"]
    for m in data.get("hf_models", [])[:6]:
        lines.append(f"| Model | `{m['id']}` | {m['pipeline_tag']} | {m['likes']:,} likes / {m['downloads']:,} dl |")
    for d in data.get("hf_datasets", [])[:4]:
        lines.append(f"| Dataset | `{d['id']}` | benchmark/data | {d['likes']:,} likes / {d['downloads']:,} dl |")

    lines += ["", "## 6. Latest Core AI & Data Framework Releases (GitHub Atom)"]
    for rel in data.get("framework_releases", []):
        lines.append(f"- **{rel['framework']}** (`{rel['repo']}`): `{rel['release']}` ({rel['published']}) — {rel['url']}")

    lines += ["", "## 7. TabArena — Tabular Foundation Models & GBDTs (Check Commercial License!)", "| Rank | Model | Org | Elo | Train/Pred (s/1K) | Commercial | License |", "|---:|---|---|---:|---|---|---|"]
    for idx, r in enumerate(data.get("tabarena_lb", [])[:10], start=1):
        lines.append(f"| {idx} | [{r['model']}]({r['url']}) | {r['org'] or '-'} | {r['elo']} | {r['train_s']}/{r['pred_s']} | `{r['commercial']}` | {r['license'] or '-'} |")

    lines += ["", "## 8. Salesforce GIFT-Eval — Time-Series Forecasting Models", "| Rank | Model | Mean Rank | Mean MAPE | Domains |", "|---:|---|---:|---:|---:|"]
    for idx, r in enumerate(data.get("gifteval_ts_lb", [])[:10], start=1):
        lines.append(f"| {idx} | `{r['model']}` | {r['mean_rank']} | {r['mean_mape'] if r['mean_mape'] is not None else '-'} | {r['domains_evaluated']} |")

    lines += ["", "## 9. Trending Non-Chat AI Models by Modality (Tabular, Time-Series, Audio/ASR, Embeddings, VLM)", "| Modality | Repo ID | Likes | Downloads |", "|---|---|---:|---:|"]
    for m in (data.get("hf_tabular_ts_models", []) + data.get("hf_audio_embed_vlm_models", []))[:17]:
        lines.append(f"| {m['modality']} | `{m['id']}` | {m['likes']:,} | {m['downloads']:,} |")

    lines += ["", "## 10. Auto-Discovered Viral AI Leaderboards & Innovation Spaces (Hugging Face)", "| Category | Space ID | Likes | Trend Score |", "|---|---|---:|---:|"]
    for s in data.get("hf_trending_leaderboards", [])[:6]:
        lines.append(f"| Leaderboard | `{s['id']}` | {s['likes']:,} | {s['trending_score']} |")
    for s in data.get("hf_trending_spaces", [])[:6]:
        lines.append(f"| Innovation Demo | `{s['id']}` | {s['likes']:,} | {s['trending_score']} |")

    lines += ["", "## 11. Kaggle Trending Models & Datasets", "| Kind | Ref | Title | Owner | Votes / Downloads |", "|---|---|---|---|---:|"]
    for km in data.get("kaggle_models", [])[:6]:
        lines.append(f"| Model | `{km['ref']}` | {km['title'][:60]} | {km['author']} | {km['votes']:,} votes |")
    for kd in data.get("kaggle_datasets", [])[:6]:
        lines.append(f"| Dataset | `{kd['ref']}` | {kd['title'][:60]} | {kd['owner']} | {kd['votes']:,} votes / {kd['downloads']:,} dl |")

    LEADERBOARD_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEADERBOARD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_daily_brief_md(data: dict, db_rows: int) -> int:
    radar = load_json(RADAR_REPORT_PATH, {"candidates": []})
    quarantine = load_json(QUARANTINE_PATH, {"items": []})
    lines: list[str] = [
        f"# Daily 47-Feed 8-Domain Omnichannel Global + Vietnam Brief (Updated: {data['fetched_at']})",
        "",
        f"> Zero-cost 47-Feed OS (`{data['feeds_succeeded']}/{TOTAL_RADAR_FEEDS}` feeds OK | Signals: **{data['total_signals']}** | 90d FTS5 DB: **{db_rows}** rows | Leaderboard: `AI_MODEL_LEADERBOARD.md` | Skill queue: **{len(radar.get('candidates', []))}** | Quarantined: **{len(quarantine.get('items', []))}**)",
        "",
        "## 1. AI Rankings (All Modalities), Frontier Models & Lab Releases",
    ]
    helm0 = (data.get("helm_capabilities") or [{}])[0]
    swe0 = ((data.get("swebench_lb") or {}).get("Verified") or [{}])[0]
    aider0 = (data.get("aider_polyglot_lb") or [{}])[0]
    tab0 = (data.get("tabarena_lb") or [{}])[0]
    ts0 = (data.get("gifteval_ts_lb") or [{}])[0]
    if helm0:
        lines.append(f"- **[LLM/Coding Rankings] HELM #1:** `{helm0.get('model')}` (`{helm0.get('mean_score')}%`) | **SWE-bench #1:** `{swe0.get('name', '-')}` (`{swe0.get('resolved', '-')}%`) | **Aider #1:** `{aider0.get('model', '-')}` (`{aider0.get('pass_rate_2', '-')}%`)")
    if tab0 or ts0:
        lines.append(f"- **[Tabular & Time-Series Rankings] TabArena #1:** `{tab0.get('model', '-')}` (Elo `{tab0.get('elo', '-')}`, Commercial=`{tab0.get('commercial', '?')}`) | **GIFT-Eval #1:** `{ts0.get('model', '-')}` (MeanRank `{ts0.get('mean_rank', '-')}`) — full tables in `AI_MODEL_LEADERBOARD.md`")
    if data.get("hf_tabular_ts_models") or data.get("hf_audio_embed_vlm_models"):
        mods = ", ".join(f"`{m['id']}` ({m['modality']})" for m in (data.get("hf_tabular_ts_models", [])[:2] + data.get("hf_audio_embed_vlm_models", [])[:3]))
        lines.append(f"- **[Trending Modality Models]** {mods}")
    if data.get("hf_trending_spaces"):
        sps = ", ".join(f"`{s['id']}` ({s['trending_score']})" for s in data.get("hf_trending_spaces", [])[:4])
        lines.append(f"- **[Viral AI Innovation Spaces]** {sps}")
    if data.get("kaggle_models") or data.get("kaggle_datasets"):
        km_txt = ", ".join(f"`{km['ref']}` ({km['votes']}v)" for km in data.get("kaggle_models", [])[:3])
        kd_txt = ", ".join(f"`{kd['ref']}` ({kd['votes']}v)" for kd in data.get("kaggle_datasets", [])[:3])
        lines.append(f"- **[Kaggle Models & Datasets]** Models: {km_txt or '-'} | Datasets: {kd_txt or '-'}")
    for m in data.get("openrouter_models", [])[:4]:
        lines.append(f"- **[New Model `{m['created_date']}`] `{m['id']}`** (`{m['modality']}`, ctx `{m['context_length']:,}`, USD `{m['price_in_1m']}/{m['price_out_1m']}`/1M)")
    for key, tag in (("openai_blog", "OpenAI"), ("anthropic_blog", "Anthropic"), ("deepmind_blog", "DeepMind"), ("google_ai_blog", "Google AI"), ("hf_blog", "HF Blog")):
        for it in data.get(key, [])[:2]:
            lines.append(f"- **[{tag}]** {it['title']} — {it['url']}")
    if data.get("framework_releases"):
        rels = ", ".join(f"{r['framework']} `{r['release']}`" for r in data["framework_releases"][:6])
        lines.append(f"- **[SDK Releases]** {rels}")

    lines += ["", "## 2. AI Research (HF Daily + Semantic Scholar + 7 arXiv Modality Tracks)"]
    for p in data.get("hf_daily", [])[:6]:
        lines.append(f"- **[HF {p['id']}]** {p['title']} (`{p['upvotes']}↑`)")
    for s in data.get("semantic_scholar_hot", [])[:3]:
        lines.append(f"- **[S2/{s.get('year', '')}]** {s['title']} (cited `{s.get('cited_by', 0)}`) — {s.get('url', '')}")
    for track, items in (data.get("arxiv_tracks") or {}).items():
        if items:
            it = items[0]
            lines.append(f"- **[arXiv {track}]** [{it['id']}] ({it['published']}) {it['title']}")

    lines += ["", "## 3. Multidisciplinary Science & Biomed (Nature, Science, OpenAlex, PubMed, bioRxiv/medRxiv)"]
    for w in data.get("openalex_hot", [])[:3]:
        lines.append(f"- **[OpenAlex]** {w['title']} (*{w['venue']}*, cited `{w['cited_by']}`)")
    for it in data.get("nature_rss", [])[:3]:
        lines.append(f"- **[Nature]** {it['title']} — {it['url']}")
    for it in data.get("science_rss", [])[:3]:
        lines.append(f"- **[Science]** {it['title']} — {it['url']}")
    for e in data.get("europe_pmc", [])[:3]:
        lines.append(f"- **[PubMed]** {e['title']} (*{e['journal']}*, cited `{e['cited_by']}`)")
    for b in data.get("biorxiv_medrxiv", [])[:4]:
        lines.append(f"- **[{b['server']}/{b['category']}]** {b['title']} ({b['date']})")

    lines += ["", "## 4. Dev Tools & Global Tech Engineering"]
    for g in data.get("github_tools", [])[:5]:
        lines.append(f"- **[GitHub 14d] `{g['repo']}`** (`{g['stars']}*`, `{g['language']}`) — {g['description']}")
    for key, tag in (("techcrunch_ai", "TechCrunch"), ("mit_tech_review", "MIT TechRev"), ("ars_technica", "Ars")):
        for it in data.get(key, [])[:2]:
            lines.append(f"- **[{tag}]** {it['title']} — {it['url']}")
    for h in data.get("hackernews_top", [])[:3]:
        lines.append(f"- **[HN {h['score']} pts]** {h['title']} — {h['url']}")
    for lb in data.get("lobsters_top", [])[:2]:
        lines.append(f"- **[Lobste.rs {lb['score']} pts]** {lb['title']} — {lb['url']}")

    lines += ["", "## 5. Global Macro, Policy & Security"]
    for key, tag in (("cnbc_business", "CNBC"), ("bbc_business", "BBC Biz"), ("fed_press", "US Fed"), ("worldbank_news", "World Bank")):
        for it in data.get(key, [])[:2]:
            lines.append(f"- **[{tag}]** {it['title']} — {it['url']}")
    for k in data.get("cisa_kev", [])[:4]:
        lines.append(f"- **[CISA KEV `{k['cve']}` ({k['date_added']})]** {k['vendor']} {k['product']} — {k['description']}")

    lines += ["", "## 6. Vietnam Economy, Tech & Law (VnExpress, Tuổi Trẻ, VietNamNet)"]
    for key, tag in (
        ("vnexpress_biz", "VnExpress KD"), ("vnexpress_tech", "VnExpress Số hóa"), ("vnexpress_law", "VnExpress Pháp luật"),
        ("tuoitre_biz", "Tuổi Trẻ KD"), ("tuoitre_tech", "Tuổi Trẻ CN"),
        ("vietnamnet_biz", "VietNamNet KD"), ("vietnamnet_law", "VietNamNet Pháp luật"),
    ):
        for it in data.get(key, [])[:2]:
            lines.append(f"- **[{tag}]** {it['title']} — {it['url']}")

    lines += ["", "## 7. GitHub Skill Radar Queue (Unimported — AST10 Gate Required)"]
    for c in radar.get("candidates", [])[:5]:
        lines.append(f"- `{c['repo']}` (`{c.get('stars', 0)}*`, `SKILL.md={c.get('skill_md_count', '?')}`) — {c.get('description', '')}")

    if data.get("errors"):
        lines += ["", "## Radar Warnings"] + [f"- `{err}`" for err in data["errors"]]

    brief_text = "\n".join(lines) + "\n"
    DAILY_BRIEF_PATH.parent.mkdir(parents=True, exist_ok=True)
    DAILY_BRIEF_PATH.write_text(brief_text, encoding="utf-8")

    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    (HISTORY_DIR / f"{utc_now().strftime('%Y-%m-%d')}.md").write_text(brief_text, encoding="utf-8")
    cutoff = (utc_now() - timedelta(days=HISTORY_RETENTION_DAYS)).strftime("%Y-%m-%d")
    for old_f in HISTORY_DIR.glob("*.md"):
        if old_f.stem < cutoff:
            try:
                old_f.unlink()
            except OSError:
                pass
    return sum(1 for _ in HISTORY_DIR.glob("*.md"))


def run_omni_radar() -> tuple[int, dict]:
    errors: list[str] = []
    results: dict[str, object] = {}
    telemetry: list[dict] = []

    def _exec(spec: tuple[str, str, str, object]) -> tuple[str, str, str, object, str | None, int]:
        key, domain, label, fn = spec
        t0 = time.perf_counter()
        try:
            payload = fn()  # type: ignore[operator]
            ms = int((time.perf_counter() - t0) * 1000)
            return key, domain, label, payload, None, ms
        except Exception as exc:
            ms = int((time.perf_counter() - t0) * 1000)
            empty: object = {} if key in {"swebench_lb", "arxiv_tracks"} else []
            return key, domain, label, empty, f"{key}: {exc}", ms

    feeds_succeeded = 0
    total_signals = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        for key, domain, label, payload, err, ms in ex.map(_exec, FEED_SPECS):
            results[key] = payload
            cnt = _item_count(payload)
            ok = (err is None and cnt > 0)
            if err:
                errors.append(err)
            elif cnt == 0:
                errors.append(f"{key}: empty payload")
            else:
                feeds_succeeded += 1
                total_signals += cnt
            telemetry.append({
                "key": key, "domain": domain, "label": label,
                "ok": ok, "count": cnt, "latency_ms": ms, "error": err or ("" if cnt > 0 else "empty"),
            })

    _update_feed_health(telemetry)
    total_papers = (
        len(results.get("hf_daily") or [])  # type: ignore[arg-type]
        + _item_count(results.get("arxiv_tracks"))
        + len(results.get("openalex_hot") or [])  # type: ignore[arg-type]
        + len(results.get("nature_rss") or [])  # type: ignore[arg-type]
        + len(results.get("science_rss") or [])  # type: ignore[arg-type]
        + len(results.get("europe_pmc") or [])  # type: ignore[arg-type]
        + len(results.get("biorxiv_medrxiv") or [])  # type: ignore[arg-type]
        + len(results.get("semantic_scholar_hot") or [])  # type: ignore[arg-type]
    )

    paper_data = {
        "fetched_at": utc_now_iso(),
        "domains_total": DOMAINS_COUNT,
        "feeds_total": TOTAL_RADAR_FEEDS,
        "feeds_succeeded": feeds_succeeded,
        "total_papers": total_papers,
        "total_signals": total_signals,
        **results,
        "errors": errors,
    }
    save_json_atomic(PAPER_RADAR_PATH, paper_data)
    db_rows = _update_trend_db(paper_data)
    _write_leaderboard_md(paper_data)
    history_count = _write_daily_brief_md(paper_data, db_rows=db_rows)

    state = load_json(SYNC_STATE_PATH, {"seen_conversations": []})
    state["last_paper_check"] = utc_now_iso()
    save_json_atomic(SYNC_STATE_PATH, state)

    summary = {
        "fetched_at": paper_data["fetched_at"],
        "feeds_succeeded": f"{feeds_succeeded}/{TOTAL_RADAR_FEEDS}",
        "domains_total": DOMAINS_COUNT,
        "total_papers": total_papers,
        "total_signals": total_signals,
        "trend_db_rows": db_rows,
        "history_files_count": history_count,
        "daily_brief": str(DAILY_BRIEF_PATH),
        "leaderboard": str(LEADERBOARD_PATH),
        "errors": errors,
    }
    return (0 if total_signals > 0 else 1), summary


def run_audit_feeds() -> tuple[int, dict]:
    health = load_json(FEED_HEALTH_PATH, {})
    if not health.get("feeds"):
        rc, _ = run_omni_radar()
        if rc != 0:
            return 1, {"error": "Initial radar run failed"}
        health = load_json(FEED_HEALTH_PATH, {})
    feeds = health.get("feeds") or {}
    by_domain: dict[str, dict] = {}
    issues: list[dict] = []
    for key, info in feeds.items():
        dom = info.get("domain", "other")
        st = info.get("status", "UNKNOWN")
        bucket = by_domain.setdefault(dom, {"healthy": 0, "slow": 0, "degraded_or_dead": 0, "total": 0})
        bucket["total"] += 1
        if st == "HEALTHY":
            bucket["healthy"] += 1
        elif st == "SLOW":
            bucket["slow"] += 1
            issues.append({"feed": key, "domain": dom, "status": st, "latency_ms": info.get("latency_ms")})
        else:
            bucket["degraded_or_dead"] += 1
            issues.append({"feed": key, "domain": dom, "status": st, "error": info.get("last_error")})

    healthy_total = sum(1 for v in feeds.values() if v.get("status") in {"HEALTHY", "SLOW"})
    return 0, {
        "updated_at": health.get("updated_at"),
        "healthy_or_ok": f"{healthy_total}/{len(feeds)}",
        "by_domain": by_domain,
        "issues": issues,
    }


def _sanitize_fts_query(raw: str) -> str:
    tokens = [t.strip() for t in re.split(r"\s+", raw.strip()) if t.strip()]
    return " ".join(tok if tok in {"OR", "AND", "NOT"} else f'"{tok.replace(chr(34), "")}"' for tok in tokens)


def search_trends(query: str, limit: int = 10, category: str = "", domain: str = "") -> dict:
    if not TREND_DB_PATH.exists():
        return {"error": "radar_history.db not built yet; run papers first", "count": 0, "results": []}
    t0 = time.perf_counter()
    raw_q = (query or "").strip()
    cat_f = (category or "").strip().lower()
    dom_f = (domain or "").strip().lower()
    lim = max(1, min(int(limit), 50))

    with sqlite3.connect(TREND_DB_PATH, timeout=10) as conn:
        _ensure_trend_schema(conn)
        conn.row_factory = sqlite3.Row
        sql = "SELECT url, fetched_date, domain, source, category, title, summary FROM trends_fts WHERE trends_fts MATCH ? "
        params: list[object] = [raw_q]
        if dom_f:
            sql += "AND LOWER(domain) LIKE ? "
            params.append(f"%{dom_f}%")
        if cat_f:
            sql += "AND LOWER(category) LIKE ? "
            params.append(f"%{cat_f}%")
        sql += "ORDER BY fetched_date DESC, bm25(trends_fts) LIMIT ?"
        params.append(lim)
        try:
            fetched = conn.execute(sql, params).fetchall()
        except sqlite3.OperationalError:
            params[0] = _sanitize_fts_query(raw_q)
            try:
                fetched = conn.execute(sql, params).fetchall()
            except sqlite3.OperationalError:
                lsql = "SELECT url, fetched_date, domain, source, category, title, summary FROM trends WHERE (title LIKE ? OR summary LIKE ?)"
                lparams: list[object] = [f"%{raw_q}%", f"%{raw_q}%"]
                if dom_f:
                    lsql += " AND LOWER(domain) LIKE ?"
                    lparams.append(f"%{dom_f}%")
                if cat_f:
                    lsql += " AND LOWER(category) LIKE ?"
                    lparams.append(f"%{cat_f}%")
                lsql += " ORDER BY fetched_date DESC LIMIT ?"
                lparams.append(lim)
                fetched = conn.execute(lsql, lparams).fetchall()
        rows = [dict(r) for r in fetched]

    return {
        "query": raw_q,
        "domain": dom_f or None,
        "category": cat_f or None,
        "count": len(rows),
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "results": rows,
    }


def _topic_arxiv(query: str, limit: int) -> list[dict]:
    ns = {"a": "http://www.w3.org/2005/Atom"}
    tokens = [t for t in re.findall(r"[A-Za-z0-9_-]+", query) if len(t) >= 2][:4]
    expr = " AND ".join(f"all:{t}" for t in tokens) if len(tokens) > 1 else f"all:{query}"
    url = (
        "https://export.arxiv.org/api/query?search_query="
        + urllib.parse.quote(expr)
        + f"&sortBy=relevance&sortOrder=descending&max_results={limit}"
    )
    root = ET.fromstring(http_get_text(url, accept="application/atom+xml", timeout=12))
    out: list[dict] = []
    for entry in root.findall("a:entry", ns)[:limit]:
        aid = (entry.findtext("a:id", "", ns) or "").split("/abs/")[-1]
        title = _clean_text(entry.findtext("a:title", "", ns), 180)
        if title:
            out.append({
                "id": aid,
                "title": title,
                "published": (entry.findtext("a:published", "", ns) or "")[:10],
                "url": f"https://arxiv.org/abs/{aid}",
            })
    return out


def _topic_openalex(query: str, limit: int) -> list[dict]:
    url = (
        "https://api.openalex.org/works?search="
        + urllib.parse.quote(query)
        + f"&filter=is_paratext:false&sort=relevance_score:desc&per-page={limit}"
        "&select=id,doi,title,publication_year,cited_by_count,primary_location"
    )
    data = json.loads(http_get_text(url, timeout=18))
    return [
        {
            "title": _clean_text(w.get("title"), 180),
            "year": w.get("publication_year") or "",
            "cited_by": int(w.get("cited_by_count") or 0),
            "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "Preprint",
            "url": w.get("doi") or w.get("id") or "",
        }
        for w in data.get("results", []) if w.get("title")
    ][:limit]


def _topic_hf_models(query: str, limit: int) -> list[dict]:
    for term in (query, *(query.split()[:1] if " " in query else [])):
        url = f"https://huggingface.co/api/models?search={urllib.parse.quote(term)}&sort=likes&direction=-1&limit={limit}"
        raw = json.loads(http_get_text(url, timeout=10))
        out = [
            {
                "id": m.get("id") or m.get("modelId") or "",
                "task": m.get("pipeline_tag") or "-",
                "likes": int(m.get("likes") or 0),
                "downloads": int(m.get("downloads") or 0),
                "url": f"https://huggingface.co/{m.get('id') or m.get('modelId') or ''}",
            }
            for m in raw if (m.get("id") or m.get("modelId"))
        ][:limit]
        if out:
            return out
    return []


def _topic_github(query: str, limit: int) -> list[dict]:
    url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(query)}&sort=stars&order=desc&per_page={limit}"
    headers = {"User-Agent": "antigravity-vault-radar/6.2", "Accept": "application/vnd.github+json"}
    gh_tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if gh_tok:
        headers["Authorization"] = f"Bearer {gh_tok}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=12) as resp:
        raw = resp.read()
        if raw[:2] == b"\x1f\x8b" or "gzip" in (resp.headers.get("Content-Encoding") or "").lower():
            try:
                raw = gzip.decompress(raw)
            except OSError:
                pass
        data = json.loads(raw.decode("utf-8", errors="ignore"))
    return [
        {
            "repo": r.get("full_name") or "",
            "stars": int(r.get("stargazers_count") or 0),
            "language": r.get("language") or "-",
            "license": ((r.get("license") or {}) if isinstance(r.get("license"), dict) else {}).get("spdx_id") or "-",
            "description": _clean_text(r.get("description"), 150),
            "url": r.get("html_url") or "",
        }
        for r in (data.get("items") or [])[:limit] if r.get("full_name")
    ]


def run_topic_radar(query: str, limit: int = 5, save_brief: bool = False) -> dict:
    """Legal, zero-cost Sci-Bot + Kaggle multi-angle topic synthesis across 7 live APIs + 90d FTS5."""
    clean_q = " ".join((query or "").split())
    lim = max(1, min(int(limit), 12))
    tasks = {
        "openalex": lambda: _topic_openalex(clean_q, lim),
        "arxiv": lambda: _topic_arxiv(clean_q, lim),
        "semantic_scholar": lambda: _fetch_semantic_scholar_papers(query=clean_q, limit=lim, recent_only=False),
        "hf_models": lambda: _topic_hf_models(clean_q, lim),
        "hf_spaces": lambda: _fetch_hf_spaces_query(clean_q, lim),
        "kaggle_models": lambda: _fetch_kaggle_models(lim, search=clean_q),
        "kaggle_datasets": lambda: _fetch_kaggle_datasets(lim, search=clean_q),
        "github_repos": lambda: _topic_github(clean_q, lim),
        "vault_90d_history": lambda: search_trends(clean_q, limit=lim).get("results", []),
    }

    sources: dict[str, list[dict]] = {}
    errors: dict[str, str] = {}

    def _run_one(item: tuple[str, object]) -> tuple[str, list[dict], str | None]:
        k, fn = item
        try:
            res = fn()  # type: ignore[operator]
            return k, (res if isinstance(res, list) else []), None
        except Exception as exc:
            return k, [], str(exc)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for key, rows, err in ex.map(_run_one, tasks.items()):
            sources[key] = rows
            if err:
                errors[key] = err

    md: list[str] = [f"# Multi-Angle Topic Synthesis: `{clean_q}`", f"> Generated: {utc_now_iso()} | Free Open-Access APIs + 90d FTS5 Vault"]
    md += ["", "## 1. High-Impact Academic Papers (OpenAlex & Semantic Scholar / arXiv)"]
    for p in sources["openalex"][:lim]:
        md.append(f"- **[OpenAlex {p['year']}]** {p['title']} (*{p['venue']}*, cited `{p['cited_by']}`) — {p['url']}")
    for p in sources["semantic_scholar"][:lim]:
        md.append(f"- **[S2/{p['year']}]** {p['title']} (cited `{p['cited_by']}`) — {p['url']}")
    for p in sources["arxiv"][:lim]:
        md.append(f"- **[arXiv {p['id']}]** ({p['published']}) {p['title']} — {p['url']}")

    md += ["", "## 2. Models, Benchmarks & Spaces (Hugging Face & Kaggle)"]
    for m in sources["hf_models"][:lim]:
        md.append(f"- **[HF Model `{m['id']}`]** `{m['task']}` | `{m['likes']:,}` likes / `{m['downloads']:,}` dl — {m['url']}")
    for s in sources["hf_spaces"][:lim]:
        md.append(f"- **[HF Space `{s['id']}`]** `{s['sdk']}` | trend `{s['trending_score']}` — {s['url']}")
    for km in sources["kaggle_models"][:lim]:
        md.append(f"- **[Kaggle Model `{km['ref']}`]** {km['title']} (`{km['votes']}` votes) — {km['url']}")
    for kd in sources["kaggle_datasets"][:lim]:
        md.append(f"- **[Kaggle Dataset `{kd['ref']}`]** {kd['title']} (`{kd['votes']}` votes, `{kd['license']}`) — {kd['url']}")

    md += ["", "## 3. Open-Source Codebases & 90-Day Vault Memory"]
    for g in sources["github_repos"][:lim]:
        md.append(f"- **[GitHub `{g['repo']}`]** (`{g['stars']:,}*`, `{g['language']}`, `{g['license']}`) — {g['description']} ({g['url']})")
    for h in sources["vault_90d_history"][:lim]:
        md.append(f"- **[Vault FTS5 {h.get('fetched_date', '')} | {h.get('source', '')}]** {h.get('title', '')} — {h.get('summary', '')}")

    markdown_brief = "\n".join(md) + "\n"
    saved_path = ""
    if save_brief:
        slug = re.sub(r"[^a-z0-9]+", "-", clean_q.lower()).strip("-")[:60] or "topic"
        out_path = INDEX_DIR / "topic_briefs" / f"{slug}.md"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(markdown_brief, encoding="utf-8")
        saved_path = str(out_path)

    return {
        "query": clean_q,
        "generated_at": utc_now_iso(),
        "summary_counts": {k: len(v) for k, v in sources.items()},
        "saved_brief": saved_path,
        "errors": errors,
        "sources": sources,
        "markdown_brief": markdown_brief,
    }
