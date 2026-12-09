package com.proofly.backend.api.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.Size;
import java.util.List;

/**
 * {@code POST /api/v1/research/batch} body.
 *
 * @param productQueries list of specific product queries to research in parallel (1 to 10)
 * @param demoMode       optional override of the server's {@code DEMO_MODE} default
 */
public record CreateBatchResearchRequest(

        @NotEmpty(message = "productQueries must contain at least one product query")
        @Size(max = 10, message = "productQueries must contain at most 10 products at a time")
        @Schema(example = "[\"Sony WH-1000XM6\", \"Dyson V15 Detect\"]", requiredMode = Schema.RequiredMode.REQUIRED)
        List<@NotBlank(message = "productQueries entries must not be blank")
             @Size(min = 2, max = 500, message = "each productQuery must be between 2 and 500 characters")
             String> productQueries,

        @Schema(description = "Optional override of the server DEMO_MODE default", nullable = true)
        Boolean demoMode) {
}
