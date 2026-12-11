import React, { useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Cpu,
  Eye,
  Maximize2,
  Ruler,
  ScanLine,
  ShieldAlert,
  Sparkles,
  X,
} from 'lucide-react';

export default function BlueprintInspector({
  pack,
  blueprintUrl,
  itemMeta,
  extraction,
  isScanning,
}) {
  const [zoomOpen, setZoomOpen] = useState(false);
  const labels = pack?.entity_labels || {};

  return (
    <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
      {/* Left: Visual Blueprint / Schematic / Photo Viewer */}
      <div className="xl:col-span-7 bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden flex flex-col">
        <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between bg-[#111A2E]">
          <div className="flex items-center gap-2.5 min-w-0">
            <div
              className="w-2 h-2 rounded-full shrink-0"
              style={{
                backgroundColor: pack?.accent_color || '#38BDF8',
                boxShadow: `0 0 8px ${pack?.accent_color || '#38BDF8'}`,
              }}
            />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-200 truncate">
              {labels.doc_viewer_title || 'Technical Blueprint & Scope Viewer'}
            </span>
            <span className="font-mono text-[11px] px-2 py-0.5 rounded bg-slate-800 text-sky-300 border border-sky-500/20 shrink-0">
              {itemMeta?.doc_code || 'CUSTOM-UPLOAD'}
            </span>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            {isScanning && (
              <span className="inline-flex items-center gap-1.5 text-[11px] font-mono text-sky-300 bg-sky-500/10 border border-sky-500/30 px-2.5 py-0.5 rounded-full animate-pulse">
                <ScanLine className="w-3.5 h-3.5" />
                GEMINI 4 HYDROGEN SCANNING
              </span>
            )}
            {blueprintUrl && (
              <button
                onClick={() => setZoomOpen(true)}
                className="p-1.5 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 hover:text-white transition cursor-pointer"
                title="Expand Fullscreen View"
              >
                <Maximize2 className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>

        <div className="relative bg-[#0B1220] flex-1 min-h-[300px] flex items-center justify-center p-2 overflow-hidden">
          {blueprintUrl ? (
            <>
              <img
                src={blueprintUrl}
                alt={itemMeta?.title || 'Technical Blueprint'}
                className="w-full h-auto max-h-[415px] object-contain rounded-lg border border-slate-800/80 shadow-2xl cursor-zoom-in"
                onClick={() => setZoomOpen(true)}
              />
              {isScanning && (
                <div className="pointer-events-none absolute inset-0 overflow-hidden">
                  <div className="w-full h-24 bg-gradient-to-b from-transparent via-sky-400/25 to-transparent border-b-2 border-sky-400 shadow-[0_0_24px_#38BDF8] animate-scanline" />
                </div>
              )}
            </>
          ) : (
            <div className="text-center py-16 text-slate-500">
              <Eye className="w-10 h-10 mx-auto mb-2 opacity-40" />
              <p className="text-sm">Select a package or upload a drawing / photo / BOQ PDF</p>
            </div>
          )}
        </div>
      </div>

      {/* Right: Gemini 4 Hydrogen Multimodal Vision Extraction */}
      <div className="xl:col-span-5 bg-[#0E1525] border border-slate-800/90 rounded-2xl flex flex-col overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between bg-[#111A2E]">
          <div className="flex items-center gap-2 min-w-0">
            <Cpu className="w-4 h-4 text-[#E31837] shrink-0" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-200 truncate">
              {labels.extraction_title || 'Vision & Document Extraction'}
            </span>
          </div>
          {extraction ? (
            <span className="inline-flex items-center gap-1 text-[11px] font-mono px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 shrink-0">
              <CheckCircle2 className="w-3 h-3" />
              {Math.round(extraction.vision_confidence_pct || 96)}% CONF
            </span>
          ) : (
            <span className="text-[11px] font-mono text-slate-400 shrink-0">Standby</span>
          )}
        </div>

        <div className="p-4 flex-1 overflow-y-auto space-y-3.5 max-h-[425px]">
          {!extraction ? (
            <div className="h-full flex flex-col items-center justify-center text-center py-6 px-4">
              <div className="w-12 h-12 rounded-2xl bg-[#E31837]/10 border border-[#E31837]/30 flex items-center justify-center mb-3">
                <Sparkles className="w-6 h-6 text-[#E31837]" />
              </div>
              <p className="text-sm font-medium text-slate-200 mb-1">
                Ready for Multimodal {pack?.code || 'PRAMAN'} Vision Audit
              </p>
              <p className="text-xs text-slate-400 max-w-xs leading-relaxed">
                Click <strong className="text-white">Run Aven-M (Gemini 4 Hydrogen)</strong> above to read visual specifications, map DNA rates, and expose leakage automatically.
              </p>
              {itemMeta?.summary && (
                <div className="mt-4 p-3 rounded-xl bg-slate-900/80 border border-slate-800 text-left w-full">
                  <div className="text-[10px] font-mono uppercase text-sky-400 mb-1">
                    {pack?.code} Package Scope Preview
                  </div>
                  <p className="text-xs text-slate-400 leading-relaxed">{itemMeta.summary}</p>
                </div>
              )}
            </div>
          ) : (
            <>
              <p className="text-xs text-slate-300 leading-relaxed bg-slate-900/70 p-3 rounded-xl border border-slate-800">
                {extraction.engineering_summary}
              </p>

              <div className="grid grid-cols-2 gap-2.5">
                <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-2.5">
                  <div className="text-[10px] font-mono uppercase text-slate-400">Primary Spec Detected</div>
                  <div className="text-xs font-semibold text-white mt-0.5 truncate" title={extraction.primary_spec_detected}>
                    {extraction.primary_spec_detected}
                  </div>
                  <div className="text-[10px] font-mono text-sky-400 mt-0.5">
                    DNA Index: {extraction.recommended_dna_code}
                  </div>
                </div>
                <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-2.5">
                  <div className="text-[10px] font-mono uppercase text-slate-400">Scope / Envelope</div>
                  <div className="text-xs font-semibold text-white mt-0.5 font-mono truncate" title={extraction.envelope_or_scope_metric}>
                    {extraction.envelope_or_scope_metric}
                  </div>
                  <div className="text-[10px] font-mono text-emerald-400 mt-0.5">
                    {extraction.category_group}
                  </div>
                </div>
              </div>

              <div>
                <div className="flex items-center gap-1.5 text-[11px] font-mono uppercase text-amber-400 mb-1.5">
                  <Ruler className="w-3.5 h-3.5" />
                  Critical Specs, Codes &amp; Tolerances
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {(extraction.critical_specs_and_tolerances || []).map((tol, idx) => (
                    <span
                      key={idx}
                      className="text-[11px] font-mono px-2 py-1 rounded-lg bg-amber-500/10 text-amber-200 border border-amber-500/25"
                    >
                      {tol}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <div className="text-[11px] font-mono uppercase text-sky-400 mb-1.5">
                  Standards, SOP Rules &amp; Special Requirements
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {(extraction.compliance_and_special_reqs || []).map((sf, idx) => (
                    <span
                      key={idx}
                      className="text-[11px] px-2 py-1 rounded-lg bg-sky-500/10 text-sky-200 border border-sky-500/20"
                    >
                      {sf}
                    </span>
                  ))}
                </div>
              </div>

              {(extraction.ambiguities_and_leakage_risks || []).length > 0 && (
                <div className="bg-rose-950/30 border border-rose-500/30 rounded-xl p-3">
                  <div className="flex items-center gap-1.5 text-[11px] font-mono uppercase text-rose-300 font-semibold mb-1.5">
                    <ShieldAlert className="w-3.5 h-3.5" />
                    Leakage Traps &amp; Scope Ambiguities Flagged
                  </div>
                  <ul className="space-y-1.5">
                    {extraction.ambiguities_and_leakage_risks.map((risk, idx) => (
                      <li key={idx} className="text-xs text-rose-100/90 flex items-start gap-2">
                        <AlertTriangle className="w-3.5 h-3.5 text-rose-400 shrink-0 mt-0.5" />
                        <span>{risk}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {/* Fullscreen Zoom Modal */}
      {zoomOpen && blueprintUrl && (
        <div
          className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-6"
          onClick={() => setZoomOpen(false)}
        >
          <div className="relative max-w-6xl w-full" onClick={(e) => e.stopPropagation()}>
            <button
              onClick={() => setZoomOpen(false)}
              className="absolute -top-11 right-0 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-white text-xs font-medium cursor-pointer"
            >
              <X className="w-4 h-4" /> Close Fullscreen View
            </button>
            <img
              src={blueprintUrl}
              alt="Full Resolution Technical Blueprint"
              className="w-full h-auto max-h-[85vh] object-contain rounded-xl border border-slate-700 shadow-2xl"
            />
          </div>
        </div>
      )}
    </div>
  );
}
