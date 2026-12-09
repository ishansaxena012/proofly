"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight, ExternalLink, FileText, Loader2, Plus, X } from "lucide-react";

import { ErrorState } from "@/components/common/states";
import { JobStatusBadge } from "@/components/common/status-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useResearchJobs, useStartBatchResearch, useStartResearch } from "@/lib/queries";
import { isReportReady, isTerminalStatus } from "@/lib/types";
import { humanizeEnum } from "@/lib/utils";

/** Examples are illustrative product names, not results or endorsements. */
const EXAMPLES = [
  "Sony WH-1000XM6",
  "Dyson V15 Detect",
  "Kindle Paperwhite (12th gen)",
  "Fujifilm X100VI",
];

/** Query shapes that describe a category rather than one product. */
const CATEGORY_SIGNALS = [
  /\bbest\b/i,
  /\btop\s*\d+\b/i,
  /\bvs\.?\b/i,
  /\bversus\b/i,
  /\bcompare\b/i,
  /\bunder\s*\$?\d+/i,
  /\bcheapest\b/i,
  /\brecommend/i,
];

const MAX_BATCH_SIZE = 10;

export function StartResearchForm() {
  const router = useRouter();
  const startResearch = useStartResearch();
  const startBatchResearch = useStartBatchResearch();
  const jobsQuery = useResearchJobs(20);

  const [productQuery, setProductQuery] = React.useState("");
  const [queuedProducts, setQueuedProducts] = React.useState<string[]>([]);
  const [validationError, setValidationError] = React.useState<string | null>(null);
  const [batchNotice, setBatchNotice] = React.useState<string | null>(null);

  const trimmed = productQuery.trim();
  const looksLikeCategory =
    trimmed.length > 0 && CATEGORY_SIGNALS.some((pattern) => pattern.test(trimmed));

  const addProduct = (rawValue: string) => {
    setValidationError(null);
    setBatchNotice(null);
    const parts = rawValue
      .split(/\r?\n/)
      .map((item) => item.trim())
      .filter(Boolean);

    if (parts.length === 0) return;

    const next = [...queuedProducts];
    for (const part of parts) {
      if (part.length < 3) {
        setValidationError(`"${part}" is too short (at least 3 characters).`);
        return;
      }
      if (part.length > 200) {
        setValidationError(`"${part}" is too long — a product name is enough.`);
        return;
      }
      if (!next.some((existing) => existing.toLowerCase() === part.toLowerCase())) {
        if (next.length >= MAX_BATCH_SIZE) {
          setValidationError(`You can research up to ${MAX_BATCH_SIZE} products at a time.`);
          return;
        }
        next.push(part);
      }
    }

    setQueuedProducts(next);
    setProductQuery("");
  };

  const removeProduct = (index: number) => {
    setQueuedProducts((prev) => prev.filter((_, idx) => idx !== index));
    setValidationError(null);
  };

  const onSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setValidationError(null);
    setBatchNotice(null);

    const pendingItems = [...queuedProducts];
    if (trimmed) {
      if (trimmed.length < 3) {
        setValidationError("Enter the name of a specific product (at least 3 characters).");
        return;
      }
      if (trimmed.length > 200) {
        setValidationError("That query is too long — a product name is enough.");
        return;
      }
      if (!pendingItems.some((existing) => existing.toLowerCase() === trimmed.toLowerCase())) {
        pendingItems.push(trimmed);
      }
    }

    if (pendingItems.length === 0) {
      setValidationError("Enter at least one specific product name (at least 3 characters).");
      return;
    }

    if (pendingItems.length > MAX_BATCH_SIZE) {
      setValidationError(`You can research up to ${MAX_BATCH_SIZE} products at a time.`);
      return;
    }

    if (pendingItems.length === 1) {
      startResearch.mutate(pendingItems[0], {
        onSuccess: (data) => router.push(`/research/${data.researchJobId}`),
      });
      return;
    }

    startBatchResearch.mutate(pendingItems, {
      onSuccess: (data) => {
        setProductQuery("");
        setQueuedProducts([]);
        setBatchNotice(
          `Started ${data.jobs.length} parallel product research jobs. Track their progress below.`,
        );
      },
    });
  };

  const pending =
    startResearch.isPending ||
    startResearch.isSuccess ||
    startBatchResearch.isPending;

  const totalCount =
    queuedProducts.length +
    (trimmed && !queuedProducts.some((q) => q.toLowerCase() === trimmed.toLowerCase()) ? 1 : 0);

  const activeError = startResearch.error ?? startBatchResearch.error;
  const hasError = startResearch.isError || startBatchResearch.isError;
  const recentJobs = jobsQuery.data ?? [];

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Which products?</CardTitle>
          <CardDescription>
            Be specific — brand and model. Add one product for an immediate deep dive, or add
            multiple products to research them in parallel.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={onSubmit} className="space-y-4" noValidate>
            <div className="space-y-2">
              <Label htmlFor="productQuery">Product name</Label>
              <div className="flex flex-col gap-2 sm:flex-row">
                <Input
                  id="productQuery"
                  name="productQuery"
                  autoFocus
                  autoComplete="off"
                  value={productQuery}
                  onChange={(e) => setProductQuery(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && (e.ctrlKey || e.metaKey || queuedProducts.length > 0)) {
                      if (e.ctrlKey || e.metaKey) return;
                      e.preventDefault();
                      if (trimmed) {
                        addProduct(trimmed);
                      }
                    }
                  }}
                  placeholder="Sony WH-1000XM6"
                  disabled={pending}
                  aria-invalid={validationError ? true : undefined}
                  aria-describedby={
                    [
                      validationError ? "product-query-error" : null,
                      looksLikeCategory ? "product-query-hint" : null,
                    ]
                      .filter(Boolean)
                      .join(" ") || undefined
                  }
                  className="sm:flex-1"
                />
                <Button
                  type="button"
                  variant="outline"
                  size="lg"
                  disabled={pending || !trimmed || queuedProducts.length >= MAX_BATCH_SIZE}
                  onClick={() => addProduct(productQuery)}
                  className="sm:w-auto"
                >
                  <Plus aria-hidden="true" className="h-4 w-4" />
                  Add
                </Button>
                <Button type="submit" size="lg" disabled={pending} className="sm:w-auto">
                  {pending ? (
                    <>
                      <Loader2 aria-hidden="true" className="animate-spin" />
                      Starting…
                    </>
                  ) : (
                    <>
                      {totalCount > 1 ? `Start ${totalCount} researches` : "Start research"}
                      <ArrowRight aria-hidden="true" />
                    </>
                  )}
                </Button>
              </div>

              {queuedProducts.length > 0 ? (
                <div className="space-y-2 pt-2">
                  <div className="flex items-center justify-between text-xs text-muted-foreground">
                    <span>
                      Queued for parallel research ({queuedProducts.length}/{MAX_BATCH_SIZE})
                    </span>
                    <button
                      type="button"
                      disabled={pending}
                      onClick={() => setQueuedProducts([])}
                      className="underline-offset-2 hover:text-foreground hover:underline disabled:opacity-50"
                    >
                      Clear all
                    </button>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {queuedProducts.map((item, idx) => (
                      <span
                        key={`${item}-${idx}`}
                        className="inline-flex items-center gap-1.5 rounded-full border border-border bg-muted/40 px-3 py-1 text-xs font-medium text-foreground"
                      >
                        {item}
                        <button
                          type="button"
                          disabled={pending}
                          onClick={() => removeProduct(idx)}
                          aria-label={`Remove ${item}`}
                          className="rounded-full p-0.5 text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
                        >
                          <X className="h-3 w-3" aria-hidden="true" />
                        </button>
                      </span>
                    ))}
                  </div>
                </div>
              ) : null}

              {validationError ? (
                <p id="product-query-error" role="alert" className="text-sm text-destructive">
                  {validationError}
                </p>
              ) : null}

              {batchNotice ? (
                <p role="status" className="text-sm text-positive">
                  {batchNotice}
                </p>
              ) : null}

              {looksLikeCategory && !validationError ? (
                <p id="product-query-hint" className="text-sm text-caution">
                  That reads like a category or comparison. Proofly researches specific products —
                  try the exact brand and model instead.
                </p>
              ) : null}
            </div>

            <div className="flex flex-wrap items-center gap-2 pt-1">
              <span className="text-xs uppercase tracking-[0.14em] text-muted-foreground">
                Add example
              </span>
              {EXAMPLES.map((example) => (
                <button
                  key={example}
                  type="button"
                  disabled={pending}
                  onClick={() => {
                    if (queuedProducts.length > 0 || trimmed.length > 0) {
                      if (trimmed && !queuedProducts.includes(trimmed)) {
                        addProduct(`${trimmed}\n${example}`);
                      } else {
                        addProduct(example);
                      }
                    } else {
                      setProductQuery(example);
                      setValidationError(null);
                    }
                  }}
                  className="rounded-full border border-border px-3 py-1 text-xs text-muted-foreground transition-colors hover:border-foreground/30 hover:text-foreground disabled:opacity-50"
                >
                  + {example}
                </button>
              ))}
            </div>
          </form>
        </CardContent>
      </Card>

      {hasError && activeError ? (
        <ErrorState
          context="research job"
          title="Could not start the research job"
          error={activeError}
          onRetry={() => {
            startResearch.reset();
            startBatchResearch.reset();
          }}
        />
      ) : null}

      {recentJobs.length > 0 ? (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Recent &amp; active researches</CardTitle>
            <CardDescription>
              All submitted product jobs run concurrently and update automatically.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <ul className="divide-y divide-border">
              {recentJobs.map((job) => {
                const label =
                  job.product?.canonicalName ?? job.product?.rawQuery ?? "Pending product";
                const ready = isReportReady(job.status);
                const terminal = isTerminalStatus(job.status);
                return (
                  <li
                    key={job.id}
                    className="flex flex-col gap-3 py-3.5 first:pt-0 last:pb-0 sm:flex-row sm:items-center sm:justify-between"
                  >
                    <div className="min-w-0 space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="truncate text-sm font-semibold text-foreground">
                          {label}
                        </span>
                        <JobStatusBadge status={job.status} />
                      </div>
                      <p className="text-xs text-muted-foreground">
                        {!terminal && job.currentStage
                          ? `Stage: ${humanizeEnum(job.currentStage)} · `
                          : ""}
                        {job.sourceCount} sources · {job.evidenceCount} evidence · {job.claimCount}{" "}
                        claims
                      </p>
                    </div>
                    <div className="flex shrink-0 items-center gap-2">
                      <Button asChild variant="outline" size="sm">
                        <Link href={`/research/${job.id}`}>
                          Progress
                          <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
                        </Link>
                      </Button>
                      {ready ? (
                        <Button asChild size="sm">
                          <Link href={`/research/${job.id}/report`}>
                            <FileText className="h-3.5 w-3.5" aria-hidden="true" />
                            Report
                          </Link>
                        </Button>
                      ) : null}
                    </div>
                  </li>
                );
              })}
            </ul>
          </CardContent>
        </Card>
      ) : null}
    </div>
  );
}
