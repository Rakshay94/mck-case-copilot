import { z } from "zod";
export const CaseRespSchema = z.object({ case_id: z.string(), new_profit_m: z.number(), profit_delta_m: z.number(), fx_source: z.string(), recommendation: z.enum(["PURSUE_LEVER", "NEUTRAL", "REJECT_LEVER"]), latency_ms: z.number() });
