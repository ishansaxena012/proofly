package com.proofly.backend.api.dto;

import com.proofly.backend.domain.ResearchJobStatus;
import java.util.List;
import java.util.UUID;

/** {@code 202} body for {@code POST /api/v1/research/batch}. */
public record CreateBatchResearchResponse(List<Item> jobs) {

    public record Item(UUID researchJobId, String productQuery, ResearchJobStatus status) {
    }
}
