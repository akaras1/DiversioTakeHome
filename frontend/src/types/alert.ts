import { z } from 'zod';

// Define Zod schemas for runtime validation
export const employeeSchema = z.object({
  id: z.string(),
  name: z.string(),
  level: z.number(),
});

export const alertSchema = z.object({
  id: z.string(),
  employee: employeeSchema,
  severity: z.enum(['low', 'medium', 'high']),
  category: z.string(),
  created_at: z.string(), // ISO-8601 UTC string
  status: z.enum(['open', 'dismissed']),
});

export const alertsResponseSchema = z.array(alertSchema);

// Infer TypeScript types from Zod schemas
export type Employee = z.infer<typeof employeeSchema>;
export type Alert = z.infer<typeof alertSchema>;
export type AlertsResponse = z.infer<typeof alertsResponseSchema>;

// Filter types
export type Severity = 'low' | 'medium' | 'high';
export type Status = 'open' | 'dismissed';
export type Scope = 'direct' | 'subtree';

export interface AlertFilters {
  managerId: string;
  scope: Scope;
  severity?: Severity[];
  status?: Status[];
  search?: string;
}
