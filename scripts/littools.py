"""Shared helpers for literature search and reference verification.

Standard library only. Network access goes through `http_get`, which tests
replace with fakes. No personal data is sent: the User-Agent is generic.
"""
from __future__ import annotations

import difflib
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

USER_AGENT = "academic-literature-check/0.1 (research reproducibility script)"
ARXIV_API = "https://export.arxiv.org/api/query"
S2_API = "https://api.semanticscholar.org/graph/v1"
DBLP_API = "https://dblp.org/search/publ/api"
CROSSREF_API = "https://api.crossref.org/works"


class NetworkError(RuntimeError):
    """Raised when a request fails after all retries."""


def http_get(url: str, params: dict[str, Any] | None = None, *, retries: int = 5,
             backoff: float = 3.0, timeout: float = 60.0) -> bytes:
    """GET with retry on 429/5xx/network errors. Raises NetworkError."""
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as err:
            last_err = err
            if err.code == 404:
                raise NetworkError(f"HTTP 404 for {url}") from err
            if err.code not in (429, 500, 502, 503, 504):
                raise NetworkError(f"HTTP {err.code} for {url}") from err
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            last_err = err
        time.sleep(backoff * (2 ** attempt))
    raise NetworkError(f"failed after {retries} attempts: {url} ({last_err})")


def require_json(data: bytes, what: str) -> bytes:
    """Raise NetworkError if a JSON API returned something else (e.g. an HTML
    bot-challenge page). Such pages are never bypassed."""
    head = data.lstrip()[:1]
    if head not in (b"{", b"["):
        snippet = data[:80].decode("utf-8", "replace").replace("\n", " ")
        raise NetworkError(f"{what}: non-JSON response (possibly bot challenge): {snippet!r}")
    return data


# ---------------------------------------------------------------- text utils
def strip_latex(s: str) -> str:
    s = re.sub(r"\\[a-zA-Z]+\s*", " ", s)  # \emph, \textit ...
    return s.replace("{", "").replace("}", "")


def normalize_title(s: str | None) -> str:
    if not s:
        return ""
    s = strip_latex(s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def title_similarity(a: str | None, b: str | None) -> float:
    na, nb = normalize_title(a), normalize_title(b)
    if not na or not nb:
        return 0.0
    return difflib.SequenceMatcher(None, na, nb).ratio()


def surname(author: str) -> str:
    """Last name of an author string ('Last, First' or 'First Last')."""
    author = strip_latex(author).strip()
    if "," in author:
        last = author.split(",")[0]
    else:
        parts = author.split()
        last = parts[-1] if parts else ""
    last = unicodedata.normalize("NFKD", last)
    last = "".join(ch for ch in last if not unicodedata.combining(ch))
    return re.sub(r"[^a-z]", "", last.lower())


def record(source: str, title: str | None, authors: list[str], year: int | None,
           venue: str | None, ids: dict[str, str], abstract: str | None = None,
           extra: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"source": source, "title": " ".join((title or "").split()),
            "authors": authors, "year": year, "venue": venue or "",
            "ids": {k: v for k, v in ids.items() if v}, "abstract": abstract or "",
            "extra": extra or {}}


# ---------------------------------------------------------------- parsers
_ATOM = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom",
         "os": "http://a9.com/-/spec/opensearch/1.1/"}


def parse_arxiv_atom(xml_bytes: bytes) -> tuple[int | None, list[dict[str, Any]]]:
    root = ET.fromstring(xml_bytes)
    total_el = root.find("os:totalResults", _ATOM)
    total = int(total_el.text) if total_el is not None and total_el.text else None
    out = []
    for e in root.findall("a:entry", _ATOM):
        id_url = (e.findtext("a:id", default="", namespaces=_ATOM) or "").strip()
        if "arxiv.org/api/errors" in id_url:
            continue
        m = re.search(r"abs/([^v\s]+?)(v\d+)?$", id_url)
        arxiv_id = m.group(1) if m else id_url
        published = e.findtext("a:published", default="", namespaces=_ATOM) or ""
        year = int(published[:4]) if published[:4].isdigit() else None
        authors = [a.findtext("a:name", default="", namespaces=_ATOM).strip()
                   for a in e.findall("a:author", _ATOM)]
        doi = e.findtext("arxiv:doi", default="", namespaces=_ATOM)
        jref = e.findtext("arxiv:journal_ref", default="", namespaces=_ATOM)
        cats = [c.get("term", "") for c in e.findall("a:category", _ATOM)]
        out.append(record("arxiv", e.findtext("a:title", default="", namespaces=_ATOM),
                          authors, year, jref or "arXiv", {"arxiv": arxiv_id, "doi": doi},
                          (e.findtext("a:summary", default="", namespaces=_ATOM) or "").strip(),
                          {"published": published, "categories": cats,
                           "comment": (e.findtext("arxiv:comment", default="", namespaces=_ATOM)
                                       or "").strip()}))
    return total, out


def _s2_record(p: dict[str, Any]) -> dict[str, Any]:
    ext = p.get("externalIds") or {}
    return record("semantic_scholar", p.get("title"),
                  [a.get("name", "") for a in (p.get("authors") or [])],
                  p.get("year"), p.get("venue"),
                  {"arxiv": ext.get("ArXiv"), "doi": ext.get("DOI"),
                   "dblp": ext.get("DBLP"), "s2": p.get("paperId")},
                  p.get("abstract"),
                  {"citationCount": p.get("citationCount"),
                   "publicationDate": p.get("publicationDate")})


def parse_s2_search(json_bytes: bytes) -> tuple[int | None, list[dict[str, Any]]]:
    j = json.loads(json_bytes)
    return j.get("total"), [_s2_record(p) for p in (j.get("data") or [])]


def parse_s2_paper(json_bytes: bytes) -> dict[str, Any]:
    return _s2_record(json.loads(json_bytes))


def parse_dblp(json_bytes: bytes) -> tuple[int | None, list[dict[str, Any]]]:
    j = json.loads(json_bytes)
    hits = (j.get("result") or {}).get("hits") or {}
    total = int(hits.get("@total", 0)) if hits.get("@total") is not None else None
    out = []
    for h in hits.get("hit") or []:
        info = h.get("info") or {}
        a = (info.get("authors") or {}).get("author") or []
        if isinstance(a, dict):
            a = [a]
        authors = [re.sub(r"\s\d{4}$", "", x.get("text", "")) for x in a]
        year = int(info["year"]) if str(info.get("year", "")).isdigit() else None
        ee = info.get("ee") or ""
        if isinstance(ee, list):
            ee = " ".join(ee)
        arx = re.search(r"arxiv\.org/abs/([\d.]+)", ee)
        out.append(record("dblp", (info.get("title") or "").rstrip("."), authors, year,
                          info.get("venue") if isinstance(info.get("venue"), str)
                          else " ".join(info.get("venue") or []),
                          {"dblp": info.get("key"), "doi": info.get("doi"),
                           "arxiv": arx.group(1) if arx else None},
                          extra={"type": info.get("type")}))
    return total, out


def parse_crossref(json_bytes: bytes) -> tuple[int | None, list[dict[str, Any]]]:
    j = json.loads(json_bytes)
    msg = j.get("message") or {}
    items = msg.get("items") or []
    out = []
    for it in items:
        authors = []
        for a in it.get("author") or []:
            name = " ".join(x for x in (a.get("given"), a.get("family")) if x)
            authors.append(name or a.get("name", ""))
        year = None
        for key in ("published-print", "published-online", "issued", "created"):
            parts = (it.get(key) or {}).get("date-parts") or [[None]]
            if parts and parts[0] and parts[0][0]:
                year = int(parts[0][0])
                break
        title = (it.get("title") or [""])[0]
        venue = (it.get("container-title") or [""])
        venue = venue[0] if venue else ""
        out.append(record("crossref", title, authors, year, venue,
                          {"doi": it.get("DOI")}, extra={"type": it.get("type"),
                                                         "publisher": it.get("publisher")}))
    return msg.get("total-results"), out


# ---------------------------------------------------------------- API calls
def arxiv_search(query: str, max_results: int = 100) -> tuple[int | None, list[dict]]:
    data = http_get(ARXIV_API, {"search_query": query, "start": 0,
                                "max_results": max_results, "sortBy": "relevance"})
    time.sleep(3.1)  # arXiv API etiquette: >= 3 s between calls
    return parse_arxiv_atom(data)


def arxiv_by_id(arxiv_id: str) -> list[dict]:
    data = http_get(ARXIV_API, {"id_list": arxiv_id, "max_results": 1})
    time.sleep(3.1)
    return parse_arxiv_atom(data)[1]


S2_FIELDS = "title,authors,year,venue,externalIds,abstract,citationCount,publicationDate"


def s2_search(query: str, limit: int = 100) -> tuple[int | None, list[dict]]:
    # Unauthenticated Semantic Scholar is heavily rate-limited: long backoff.
    data = http_get(f"{S2_API}/paper/search", {"query": query, "limit": limit,
                                              "fields": S2_FIELDS}, retries=6, backoff=5.0)
    time.sleep(5.0)
    return parse_s2_search(require_json(data, "semantic_scholar"))


def s2_match(title: str, retries: int = 5) -> list[dict]:
    try:
        data = http_get(f"{S2_API}/paper/search/match",
                        {"query": title, "fields": S2_FIELDS}, retries=retries)
    except NetworkError as err:
        if "404" in str(err):
            return []
        raise
    time.sleep(1.5)
    return parse_s2_search(require_json(data, "semantic_scholar"))[1]


def s2_paper(paper_id: str, retries: int = 5) -> dict:
    data = http_get(f"{S2_API}/paper/{urllib.parse.quote(paper_id, safe=':')}",
                    {"fields": S2_FIELDS}, retries=retries)
    time.sleep(1.5)
    return parse_s2_paper(require_json(data, "semantic_scholar"))


def dblp_search(query: str, h: int = 100) -> tuple[int | None, list[dict]]:
    data = http_get(DBLP_API, {"q": query, "format": "json", "h": h})
    time.sleep(1.5)
    return parse_dblp(require_json(data, "dblp"))


def crossref_search(title: str, rows: int = 5) -> tuple[int | None, list[dict]]:
    data = http_get(CROSSREF_API, {"query.bibliographic": title, "rows": rows,
                                   "select": "DOI,title,author,issued,published-print,"
                                             "published-online,created,container-title,"
                                             "type,publisher"})
    time.sleep(1.0)
    return parse_crossref(require_json(data, "crossref"))


OPENALEX_API = "https://api.openalex.org/works"


def parse_openalex(json_bytes: bytes) -> tuple[int | None, list[dict[str, Any]]]:
    j = json.loads(json_bytes)
    out = []
    for w in j.get("results") or []:
        doi = (w.get("doi") or "").replace("https://doi.org/", "")
        m_arx = re.match(r"10\.48550/arxiv\.(.+)$", doi, flags=re.IGNORECASE)
        arx = m_arx.group(1) if m_arx else None
        idx = w.get("abstract_inverted_index") or {}
        pos = {p: word for word, places in idx.items() for p in places}
        venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
        out.append(record("openalex", w.get("display_name"),
                          [(a.get("author") or {}).get("display_name", "")
                           for a in w.get("authorships") or []],
                          w.get("publication_year"), venue,
                          {"arxiv": arx, "doi": doi, "openalex": (w.get("id") or "").rsplit("/", 1)[-1]},
                          " ".join(pos[k] for k in sorted(pos))))
    return (j.get("meta") or {}).get("count"), out


def openalex_search(query: str, limit: int = 50) -> tuple[int | None, list[dict]]:
    data = http_get(OPENALEX_API, {"search": query, "per-page": limit,
                                   "select": "id,doi,display_name,publication_year,authorships,"
                                             "primary_location,abstract_inverted_index"})
    time.sleep(0.5)
    return parse_openalex(require_json(data, "openalex"))
