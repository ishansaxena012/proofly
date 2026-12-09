"""Tests for Gemini AI backup research when web search cannot fetch external pages."""

from __future__ import annotations

import pytest

from app.graph.nodes.product_resolver import product_resolver_node
from app.graph.nodes.research import fetch_gemini_backup_research, web_research_node
from app.graph.nodes.planner import planner_node
from app.graph.pipeline import build_graph
from app.graph.state import initial_state
from app.models.enums import Channel, SourceStatus


async def test_fetch_gemini_backup_research_produces_valid_sources(job_context):
    state = initial_state(job_context.job_id, "Nothing Ear (a)", demo_mode=True)
    res = await product_resolver_node(job_context, state)
    product = res["product"]
    state.update(res)  # type: ignore[arg-type]
    plan_res = await planner_node(job_context, state)
    plan = plan_res["plan"]

    sources, docs, passages = await fetch_gemini_backup_research(job_context, product, plan)

    assert len(sources) >= 3
    assert len(docs) >= 3
    assert len(passages) >= 3
    assert all(s.channel == Channel.WEB for s in sources)
    assert all(s.status == SourceStatus.FETCHED for s in sources)
    assert all("ai.gemini.internal" in s.url for s in sources)
    assert any("Specifications" in s.title for s in sources)
    assert any("Review" in s.title for s in sources)
    assert any("User" in s.title for s in sources)


async def test_web_research_falls_back_to_gemini_when_search_returns_empty(job_context, monkeypatch):
    state = initial_state(job_context.job_id, "Steam Deck OLED", demo_mode=True)
    res = await product_resolver_node(job_context, state)
    state.update(res)  # type: ignore[arg-type]
    plan_res = await planner_node(job_context, state)
    state.update(plan_res)  # type: ignore[arg-type]

    # Force search_many to return empty results
    async def empty_search(*args, **kwargs):
        return []

    monkeypatch.setattr(job_context.providers.search, "search_many", empty_search)

    web_res = await web_research_node(job_context, state)

    fetched = [s for s in web_res["sources"] if s.status == SourceStatus.FETCHED]
    assert len(fetched) >= 3
    assert len(web_res["passages"]) >= 3
    assert any("Gemini AI knowledge backup was activated" in lim for lim in web_res["limitations"])


async def test_e2e_pipeline_with_ai_backup_drafts_report(job_context, monkeypatch):
    # Test a non-golden fixture product where search returns empty list
    async def empty_search(*args, **kwargs):
        return []

    monkeypatch.setattr(job_context.providers.search, "search_many", empty_search)

    state = initial_state(job_context.job_id, "DJI Pocket 3", demo_mode=True)
    graph = build_graph(job_context)
    final_state = await graph.ainvoke(state)

    report = final_state.get("report")
    assert report is not None
    assert report.overall_score >= 0
    assert report.verdict
    assert report.executive_summary
    assert len(report.sources) >= 3
    assert any("Gemini AI" in s.title for s in report.sources)


async def test_evidence_extraction_falls_back_to_gemini_when_external_pages_yield_no_evidence(
    job_context, monkeypatch
):
    from app.graph.nodes.evidence_extraction import evidence_extraction_node
    from app.models.domain import Source
    from app.models.enums import SourceType
    from app.services.chunking import build_document, split_passages

    state = initial_state(job_context.job_id, "Bambu Lab A1", demo_mode=True)
    res = await product_resolver_node(job_context, state)
    state.update(res)  # type: ignore[arg-type]
    plan_res = await planner_node(job_context, state)
    state.update(plan_res)  # type: ignore[arg-type]

    # Simulate an external web page that has text, but zero product-relevant evidence
    thin_source = Source(
        channel=Channel.WEB,
        url="https://example.invalid/thin-ad",
        title="Sponsored Ad",
        source_type=SourceType.GENERIC,
        authority_score=0.4,
        first_hand=False,
        status=SourceStatus.FETCHED,
        raw_text="Buy now! Limited time offer! Click here for deals.",
    )
    thin_doc = build_document(thin_source.id, thin_source.raw_text)
    thin_passages = split_passages(thin_doc)
    state["sources"] = [thin_source]
    state["documents"] = [thin_doc]
    state["passages"] = thin_passages

    ext_res = await evidence_extraction_node(job_context, state)

    assert len(ext_res["evidence"]) > 0
    assert any("ai.gemini.internal" in s.url for s in ext_res["sources"])
    assert any("Gemini AI knowledge backup was activated" in lim for lim in ext_res["limitations"])
