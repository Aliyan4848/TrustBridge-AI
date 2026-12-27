export type SummaryDraft = { caseId: string; text: string };

export function moderatorSummary(
  caseId: string,
  recommendations: readonly { recommended_resolution: string }[],
  draft: SummaryDraft | null,
) {
  // An intentionally cleared field is also a moderator edit.
  if (draft?.caseId === caseId) return draft.text;
  return recommendations[recommendations.length - 1]?.recommended_resolution ?? '';
}
