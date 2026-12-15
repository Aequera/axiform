import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App";

vi.mock("@tauri-apps/api/core", () => ({ invoke: vi.fn() }));

describe("Axiform Studio workspace", () => {
  beforeEach(() => {
    vi.stubGlobal("__TAURI_INTERNALS__", undefined);
  });

  it("shows a real, explicit empty state without invented security results", () => {
    render(<App />);
    expect(screen.getByRole("heading", { name: "Start with a local project" })).toBeInTheDocument();
    expect(screen.queryByText(/security score/i)).not.toBeInTheDocument();
    expect(screen.getByText(/scanning and network access are not enabled/i)).toBeInTheDocument();
  });

  it("opens all five module routes", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: /Security Center/ }));
    expect(screen.getByRole("heading", { name: "Agent configuration, with clear boundaries" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Control Center/ }));
    expect(screen.getByRole("heading", { name: "Agent activity, with clear boundaries" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Privacy Firewall/ }));
    expect(screen.getByRole("heading", { name: "Privacy boundaries, with clear boundaries" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Testing Studio/ }));
    expect(screen.getByRole("heading", { name: "Evaluation workspace, with clear boundaries" })).toBeInTheDocument();
  });

  it("explains why project import is desktop-only in browser preview", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Choose project folder" }));
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.getByText(/operating system folder picker/i)).toBeInTheDocument();
  });
});
