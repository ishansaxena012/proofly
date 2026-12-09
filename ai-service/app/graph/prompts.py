"""Prompt construction.

Every prompt states the same non-negotiable rule: work only from the supplied
material. Prompts are built from the same context dictionaries handed to the
provider, so the live and deterministic paths always see identical inputs.
"""

from __future__ import annotations

import json

GROUNDING_RULE = (
    "You are an evidence analyst. Use ONLY the material provided below. Never invent "
    "sources, quotations, statistics, model names or numbers. If the material does not "
    "support an answer, say so explicitly. Preserve disagreement between sources; never "
    "average conflicting reports into a consensus."
)


def _json(payload: object) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2, default=str)


def product_resolution_prompt(query: str) -> str:
    return (
        "You are an expert product identification engine for Proofly, an in-depth product research system.\n"
        "Your task: identify the single specific consumer/hardware/software/appliance product the user is asking about.\n\n"
        "Rules:\n"
        "- Extract canonical_name (e.g. 'Sony WH-1000XM6', 'Apple AirPods Max', 'Steam Deck OLED', 'Nothing Ear (a)', 'DJI Osmo Pocket 3', 'Logitech MX Master 3S', 'Oura Ring Gen 3', 'Kindle Paperwhite', 'Bose QuietComfort Ultra').\n"
        "- Extract brand, model, and category.\n"
        "- Resolve colloquial names, abbreviations, or common aliases (e.g. 'XM5' -> 'Sony WH-1000XM5', 'Deck OLED' -> 'Valve Steam Deck OLED', 'AirPods Pro 2' -> 'Apple AirPods Pro 2', 'Moto G06' -> 'Motorola Moto G06').\n"
        "- ONLY set ambiguous=true if the query is strictly:\n"
        "  1) A generic category search with no product or model (e.g. 'best headphones', 'wireless earbuds', 'cheap laptops', 'what coffee maker should I buy', 'running shoes')\n"
        "  2) A comparison between two or more different products (e.g. 'iPhone 15 vs Galaxy S24', 'Sony XM5 or Bose QC')\n"
        "  3) Empty or completely unresolvable nonsense.\n"
        "- If the query names a specific model, edition, generation, or product line, it is NOT ambiguous. Set ambiguous=false.\n\n"
        f"User query: {query!r}\n"
    )


def gemini_backup_research_prompt(
    product: str, brand: str, model: str, category: str, dimensions: list[str]
) -> str:
    dims_str = ", ".join(dimensions) if dimensions else "specifications, performance, reliability, value"
    return (
        f"You are an authoritative product research intelligence engine.\n"
        f"The web search system was unable to fetch external web pages for the product '{product}' "
        f"(Brand: '{brand}', Model: '{model}', Category: '{category}').\n"
        f"You must act as the primary research backup provider to supply deep, factual, and verified product research across the planned dimensions:\n"
        f"{dims_str}\n\n"
        f"Requirements:\n"
        f"Generate at least 3 distinct, highly detailed, realistic research dossiers:\n"
        f"1. 'Official Specifications & Technical Details':\n"
        f"   Detailed hardware/software specifications, dimensions, battery life, connectivity, materials, driver/processor details, and official capabilities.\n"
        f"2. 'Professional & Expert Review Roundup':\n"
        f"   Synthesis of expert tech reviews (audio/display quality, ergonomics, real-world benchmark performance, pros, cons, and direct comparison with key rivals).\n"
        f"3. 'Long-Term User Experience & Community Feedback':\n"
        f"   Synthesis of verified user reports, Reddit/forum consensus, day-to-day usability, long-term durability/reliability, software/firmware issues, common praise, and frequent complaints.\n\n"
        f"Rules:\n"
        f"- Write concrete paragraphs with numbers, metrics, and specific feature names.\n"
        f"- Maintain balanced objectivity: do not produce generic promotional fluff; include both genuine strengths and genuine criticisms/drawbacks.\n"
    )


def plan_extension_prompt(product: str, category: str, existing: list[str]) -> str:
    return (
        f"{GROUNDING_RULE}\n\n"
        "Task: propose at most three ADDITIONAL research dimensions that a buyer of this "
        "specific product would care about and that are not already covered.\n"
        "Return an empty list if nothing important is missing.\n\n"
        f"Product: {product}\nCategory: {category}\n"
        f"Dimensions already planned: {_json(existing)}\n"
    )


def evidence_extraction_prompt(product: str, passages: list[dict], dimensions: list[dict]) -> str:
    return (
        f"{GROUNDING_RULE}\n\n"
        "Task: extract discrete pieces of evidence about the product from the passages.\n"
        "Rules:\n"
        "- Every item's `text` MUST be copied verbatim from the passage it came from.\n"
        "- `passage_id` MUST be one of the ids supplied.\n"
        "- `topic` MUST be one of the supplied dimension names.\n"
        "- `evidence_type` is one of FACT, SPECIFICATION, EXPERT_OPINION, "
        "CUSTOMER_EXPERIENCE, REPEATED_PATTERN, ANECDOTE, COMPARISON, MEASUREMENT, CLAIM.\n"
        "- `sentiment` is one of POSITIVE, NEGATIVE, NEUTRAL, MIXED.\n"
        "- `strength` is one of STRONG, MODERATE, WEAK. Manufacturer marketing about its own "
        "product is never STRONG.\n"
        "- Skip passages that say nothing evaluative or factual about the product.\n\n"
        f"Product: {product}\n"
        f"Dimensions: {_json([d['name'] for d in dimensions])}\n"
        f"Passages: {_json(passages)}\n"
    )


def claim_generation_prompt(product: str, topic: str, evidence: list[dict]) -> str:
    return (
        f"{GROUNDING_RULE}\n\n"
        "Task: write the claims about this one topic that the evidence actually supports.\n"
        "Rules:\n"
        "- Reference evidence only by the ids supplied.\n"
        "- Any number in a claim must appear in the evidence you cite for it.\n"
        "- If evidence disagrees, write ONE claim that states the disagreement and cite the "
        "supporting ids and the contradicting ids. Do not pick a winner.\n"
        "- Keep wording no stronger than the evidence warrants.\n\n"
        f"Product: {product}\nTopic: {topic}\n"
        f"Evidence: {_json(evidence)}\n"
    )


def conflict_explanation_prompt(topic: str, positive: list[str], negative: list[str]) -> str:
    return (
        f"{GROUNDING_RULE}\n\n"
        "Task: explain why these two groups of reports disagree, using only conditions that "
        "the quoted text itself mentions (environment, usage, configuration, time period).\n"
        "If the text names no such condition, say the split is unexplained. Never declare one "
        "side correct.\n\n"
        f"Topic: {topic}\n"
        f"Positive reports: {_json(positive)}\n"
        f"Negative reports: {_json(negative)}\n"
    )


def verification_prompt(product: str, claims: list[dict]) -> str:
    return (
        f"{GROUNDING_RULE}\n\n"
        "Task: check each claim against the evidence quoted with it and flag any claim whose "
        "wording is stronger than its evidence (absolutes, generalisation from one report, "
        "numbers not present in the evidence, causal language the evidence does not show).\n"
        "Set overstated=true and list the issues; suggest a more cautious revised_statement "
        "that keeps only what the evidence shows.\n\n"
        f"Product: {product}\nClaims: {_json(claims)}\n"
    )


def narrative_prompt(context: dict) -> str:
    return (
        f"{GROUNDING_RULE}\n\n"
        "Task: write a short executive summary of this research run.\n"
        "Rules:\n"
        "- Use only the scores, counts and topic names supplied; introduce no new numbers.\n"
        "- Say plainly where sources disagree.\n"
        "- If the run was produced in demo mode, say so in the first sentence.\n"
        "- Do not express certainty the confidence value does not support.\n\n"
        f"{_json(context)}\n"
    )


def followup_prompt(question: str, evidence: list[dict], claims: list[dict]) -> str:
    return (
        f"{GROUNDING_RULE}\n\n"
        "Task: answer the user's question using ONLY the evidence and claims below.\n"
        "Rules:\n"
        "- Cite the evidence ids you used in cited_evidence_ids.\n"
        "- If the evidence does not answer the question, say that there is insufficient "
        "evidence and cite nothing.\n"
        "- Introduce no facts, numbers or product details that are not in the evidence.\n\n"
        f"Question: {question!r}\n"
        f"Evidence: {_json(evidence)}\n"
        f"Claims: {_json(claims)}\n"
    )
