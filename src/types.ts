export interface Project {
  id: string;
  name: string;
  canonicalPath: string;
  importedAt: string;
  lastScannedAt: string | null;
}

export type ModuleId = "inspector" | "security" | "control" | "privacy" | "testing";
