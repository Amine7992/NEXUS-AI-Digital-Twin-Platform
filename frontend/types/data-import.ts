export interface SkippedRow {
  row: number;
  reason: string;
}

export interface ImportSummary {
  id: string;
  filename: string;
  rows_imported: number;
  rows_skipped: number;
  skipped_rows: SkippedRow[];
  created_at: string;
}

export interface ImportRecord {
  id: string;
  filename: string;
  rows_imported: number;
  rows_skipped: number;
  created_at: string;
}
