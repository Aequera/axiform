import { useEffect, useMemo, useState } from "react";
import { invoke } from "@tauri-apps/api/core";
import {
  Activity, ArrowUpRight, BookOpen, Bug, Check, ChevronDown,
  FolderPlus, Fingerprint, FlaskConical, FolderGit2, LockKeyhole, Moon,
  MoreHorizontal, Search, Settings2, Shield, ShieldAlert, Sun, X,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import type { ModuleId, Project } from "./types";
import { BRAND } from "./branding";

type NavItem = { id: ModuleId; label: string; icon: LucideIcon; description: string };

const NAV_ITEMS: NavItem[] = [
  { id: "inspector", label: "Code Inspector", icon: Bug, description: "Review code and dependencies" },
  { id: "security", label: "Security Center", icon: Shield, description: "Review agent configurations" },
  { id: "control", label: "Control Center", icon: Activity, description: "Inspect agent activity" },
  { id: "privacy", label: "Privacy Firewall", icon: LockKeyhole, description: "Manage data boundaries" },
  { id: "testing", label: "Testing Studio", icon: FlaskConical, description: "Evaluate AI outputs" },
];

const MODULE_INFO: Record<ModuleId, { eyebrow: string; title: string; intro: string; note: string }> = {
  inspector: { eyebrow: "CODE INSPECTOR", title: "Project security", intro: "Bring a local project into your workspace to prepare it for security review.", note: "Scanning adapters are planned for Milestone 2. No project code is executed or uploaded during import." },
  security: { eyebrow: "SECURITY CENTER", title: "Agent configuration", intro: "Inventory supported AI coding agent configurations and review their permissions.", note: "Consent-based discovery is planned for Milestone 3. Nothing is read from your agent configuration yet." },
  control: { eyebrow: "CONTROL CENTER", title: "Agent activity", intro: "Review activity from supported coding agents through documented local interfaces.", note: "Supported integrations are planned for Milestone 4. Session content collection will require explicit permission." },
  privacy: { eyebrow: "PRIVACY FIREWALL", title: "Privacy boundaries", intro: "Set clear rules for sensitive information in supported agent integrations.", note: "Authorized privacy integrations are planned for Milestone 6. This app does not inspect or block network traffic." },
  testing: { eyebrow: "TESTING STUDIO", title: "Evaluation workspace", intro: "Organize datasets and run repeatable checks against model outputs.", note: "Evaluation workflows are planned for Milestone 5. No sample results are shown in production mode." },
};

function isDesktop(): boolean { return Boolean((window as Window & { __TAURI_INTERNALS__?: unknown }).__TAURI_INTERNALS__); }

export default function App() {
  const [activeModule, setActiveModule] = useState<ModuleId>("inspector");
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProject, setSelectedProject] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [importing, setImporting] = useState(false);
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  const [showPickerNotice, setShowPickerNotice] = useState(false);
  const [dialog, setDialog] = useState<"settings" | "documentation" | null>(null);

  const active = NAV_ITEMS.find((item) => item.id === activeModule) ?? NAV_ITEMS[0]!;
  const filteredProjects = useMemo(() => {
    const normalized = query.trim().toLocaleLowerCase();
    return projects.filter((project) => `${project.name} ${project.canonicalPath}`.toLocaleLowerCase().includes(normalized));
  }, [projects, query]);

  useEffect(() => {
    if (!isDesktop()) return;
    void invoke<Project[]>("list_projects").then(setProjects).catch((reason: unknown) => {
      setError(reason instanceof Error ? reason.message : String(reason));
    });
  }, []);

  async function importProject() {
    setError(null);
    if (!isDesktop()) { setShowPickerNotice(true); return; }
    setImporting(true);
    try {
      const project = await invoke<Project | null>("choose_and_import_project");
      if (project) {
        setProjects((current) => [project, ...current.filter((item) => item.id !== project.id)]);
        setSelectedProject(project.id);
      }
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : String(reason));
    } finally {
      setImporting(false);
    }
  }

  const selected = projects.find((project) => project.id === selectedProject);
  const info = MODULE_INFO[activeModule];

  return (
    <main className="app-shell" data-theme={theme}>
      <aside className="sidebar">
        <div className="brand-row">
          <div className="brand-mark" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 2.8 21 20H3L12 2.8Z" /><path d="M12 8v9M8.5 17H16M6 20h12" /><circle cx="12" cy="8" r="1.2" /></svg></div>
          <div className="brand-copy"><span className="brand-name">{BRAND.applicationName}</span><span className="brand-edition">{BRAND.companyName.toUpperCase()} · LOCAL SECURITY</span></div>
          <MoreHorizontal size={17} className="sidebar-menu decorative-icon" aria-hidden="true" />
        </div>

        <div className="workspace-select" aria-label="Current workspace">
          <div className="workspace-avatar">L</div><span><strong>Local workspace</strong><small>On this device</small></span><ChevronDown size={14} />
        </div>

        <div className="side-label">WORKSPACE</div>
        <nav className="primary-nav" aria-label="Main navigation">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            return <button key={item.id} className={`nav-item ${activeModule === item.id ? "active" : ""}`} onClick={() => setActiveModule(item.id)} aria-current={activeModule === item.id ? "page" : undefined}>
              <Icon size={16} strokeWidth={1.8} /><span>{item.label}</span>{item.id !== "inspector" && <span className="nav-soon" aria-label="Planned">·</span>}
            </button>;
          })}
        </nav>

        <div className="project-heading"><div className="side-label">PROJECTS</div><button className="icon-button ghost tiny" onClick={importProject} disabled={importing} aria-label="Import project"><FolderPlus size={15} /></button></div>
        <label className="project-search"><Search size={14} /><input aria-label="Search projects" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Find a project..." /></label>
        <div className="project-list">
          {filteredProjects.map((project) => <button key={project.id} className={`project-item ${selectedProject === project.id ? "selected" : ""}`} onClick={() => { setSelectedProject(project.id); setActiveModule("inspector"); }} title={project.canonicalPath}>
            <FolderGit2 size={15} /><span>{project.name}</span><span className="project-dot" />
          </button>)}
          {filteredProjects.length === 0 && <div className="project-empty">{projects.length ? "No matching projects" : "No projects yet"}</div>}
        </div>

        <div className="sidebar-spacer" />
        <div className="privacy-card"><div className="privacy-icon"><Fingerprint size={17} /></div><div><strong>Private by default</strong><p>Your projects stay on this device.</p></div><Check size={14} className="privacy-check" /></div>
        <div className="side-footer">
          <button className="footer-button" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}><span>{theme === "dark" ? <Moon size={15} /> : <Sun size={15} />}{theme === "dark" ? "Dark appearance" : "Light appearance"}</span><span className="theme-toggle" aria-label="Toggle theme"><i /></span></button>
          <button className="footer-button" onClick={() => setDialog("settings")}><span><Settings2 size={15} />Settings</span></button>
          <button className="footer-button" onClick={() => setDialog("documentation")}><span><BookOpen size={15} />Documentation</span><ArrowUpRight size={13} /></button>
        </div>
      </aside>

      <section className="main-panel">
        <header className="topbar"><div className="breadcrumbs"><span>Workspace</span><span className="crumb-slash">/</span><strong>{active.label}</strong>{selected && <><span className="crumb-slash">/</span><span>{selected.name}</span></>}</div><div className="topbar-right"><div className="local-status"><span />LOCAL ONLY</div><div className="avatar" aria-label="Local profile">B</div></div></header>

        <div className="content-scroll">
          {error && <div className="inline-error" role="alert"><ShieldAlert size={16} /><span>{error}</span><button aria-label="Dismiss error" onClick={() => setError(null)}><X size={14} /></button></div>}
          <div className="page-head"><div><div className="eyebrow"><active.icon size={13} />{info.eyebrow}</div><h1>{info.title}</h1><p className="page-intro">{info.intro}</p></div><div className="head-actions">{activeModule === "inspector" && <button className="button-primary" onClick={importProject} disabled={importing}><FolderPlus size={15} />{importing ? "Opening folder…" : "Import project"}</button>}</div></div>

          {activeModule === "inspector" ? <>
            <div className="notice-banner"><div className="notice-icon"><Shield size={16} /></div><div><strong>{BRAND.tagline}</strong><span>Import only registers a folder. Scanning and network access are not enabled in this build.</span></div><button aria-label="Learn about data handling" className="notice-link" onClick={() => setActiveModule("privacy")}>Privacy details <ArrowUpRight size={12} /></button></div>
            <div className="section-row"><div><h2>Your projects</h2><p>Choose a local codebase to prepare for inspection.</p></div><span className="count-pill">{projects.length} {projects.length === 1 ? "project" : "projects"}</span></div>
            {projects.length === 0 ? <div className="empty-card">
              <div className="empty-illustration"><div className="illustration-halo" /><div className="illustration-folder"><FolderGit2 size={27} strokeWidth={1.35} /></div><span className="orbit orbit-one" /><span className="orbit orbit-two" /></div>
              <h3>Start with a local project</h3><p>Choose a folder on this device. Axiform Studio records its location and waits for you to begin a review.</p>
              <button className="button-primary" onClick={importProject} disabled={importing}><FolderPlus size={15} />{importing ? "Opening folder…" : "Choose project folder"}</button>
              <div className="empty-footnote"><LockKeyhole size={12} />Nothing is uploaded or executed</div>
            </div> : <div className="project-grid">
              {filteredProjects.map((project) => <button key={project.id} className={`project-card ${selectedProject === project.id ? "chosen" : ""}`} onClick={() => setSelectedProject(project.id)}>
                <div className="project-card-top"><div className="project-card-icon"><FolderGit2 size={18} /></div><MoreHorizontal size={17} className="card-more" /></div>
                <h3>{project.name}</h3><p className="project-path">{project.canonicalPath}</p><div className="project-card-footer"><span className="ready-dot" />Folder registered<span className="card-arrow"><ArrowUpRight size={14} /></span></div>
              </button>)}
              <button className="add-project-card" onClick={importProject}><span><FolderPlus size={17} /></span><strong>Add another project</strong><small>Choose a folder on this device</small></button>
            </div>}
            <div className="milestone-note"><span className="milestone-mark">i</span><p>{info.note}</p></div>
          </> : <div className="module-placeholder">
            <div className="placeholder-orb"><active.icon size={25} strokeWidth={1.4} /></div><span className="status-tag"><span />IN DEVELOPMENT</span><h2>{info.title}, with clear boundaries</h2><p>{info.note}</p><div className="placeholder-divider" /><div className="placeholder-meta"><span>Current milestone</span><strong>{activeModule === "security" ? "03" : activeModule === "control" ? "04" : activeModule === "testing" ? "05" : "06"} <small>/ 07</small></strong></div>
          </div>}
          <footer className="content-footer"><span>AXIFORM STUDIO <i>·</i> VERSION 0.1.0</span><span>ALL DATA STAYS ON THIS DEVICE <span className="footer-spark">✳</span></span></footer>
        </div>
      </section>

      {showPickerNotice && <div className="modal-backdrop" role="presentation" onClick={() => setShowPickerNotice(false)}><div className="notice-modal" role="dialog" aria-modal="true" aria-labelledby="picker-title" onClick={(event) => event.stopPropagation()}><button className="icon-button modal-close" onClick={() => setShowPickerNotice(false)} aria-label="Close"><X size={16} /></button><div className="modal-icon"><FolderPlus size={20} /></div><h2 id="picker-title">Open Axiform Studio on desktop</h2><p>Project import uses the operating system folder picker and is available in the native desktop app.</p><button className="button-primary" onClick={() => setShowPickerNotice(false)}>Got it</button></div></div>}
      {dialog && <div className="modal-backdrop" role="presentation" onClick={() => setDialog(null)}><div className="notice-modal" role="dialog" aria-modal="true" aria-labelledby="utility-title" onClick={(event) => event.stopPropagation()}><button className="icon-button modal-close" onClick={() => setDialog(null)} aria-label="Close"><X size={16} /></button><div className="modal-icon">{dialog === "settings" ? <Settings2 size={19} /> : <BookOpen size={19} />}</div><h2 id="utility-title">{dialog === "settings" ? "Workspace settings" : "Axiform Studio documentation"}</h2>{dialog === "settings" ? <><p>Axiform Studio stores workspace data in this device’s application data folder. Theme preference is applied for this session.</p><button className="button-primary" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>{theme === "dark" ? "Switch to light appearance" : "Switch to dark appearance"}</button></> : <><p>Read the project README for local setup, feature status, security boundaries, and the development roadmap.</p><div className="doc-summary"><span><Check size={13} />Local project registration</span><span><X size={13} />Scanning and agent integrations</span><span><X size={13} />Network monitoring</span></div><button className="button-primary" onClick={() => setDialog(null)}>Close</button></>}</div></div>}
    </main>
  );
}
