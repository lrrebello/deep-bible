"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

// Compartilhar estudo PUBLICADO: nativo do aparelho quando existe,
// WhatsApp e Facebook explícitos, copiar link e o infográfico como
// imagem (arquivo pelo compartilhamento nativo; sem suporte, baixar a
// imagem e copiar o link). Quem chama só monta isto em estudo
// publicado — rascunho e estudo pessoal não compartilham.
type Props = {
  studyId: string | number;
  title: string;
  passageLabel?: string;
  summary?: string;
  compact?: boolean;
  canDownload?: boolean;
};

function shareText(title: string, passageLabel?: string, summary?: string): string {
  const heading = passageLabel ? `${passageLabel} — ${title}` : title;
  const cleanSummary = (summary ?? "").replace(/\s+/g, " ").trim();
  const short = cleanSummary.length > 180
    ? `${cleanSummary.slice(0, 177).trimEnd()}…`
    : cleanSummary;
  return short ? `${heading}\n${short}` : heading;
}

export function ShareStudy({ studyId, title, passageLabel, summary, compact, canDownload = true }: Props) {
  const [canNativeShare, setCanNativeShare] = useState(false);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  // Compacto (cartão da biblioteca): um botão só; as opções abrem num
  // menu sobreposto, sem alongar a estante.
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    setCanNativeShare(typeof navigator !== "undefined" && "share" in navigator);
  }, []);

  const url = typeof window === "undefined"
    ? `/estudo/${studyId}`
    : `${window.location.origin}/estudo/${studyId}`;
  const text = shareText(title, passageLabel, summary);

  async function copyLink(): Promise<boolean> {
    try {
      await navigator.clipboard.writeText(url);
      return true;
    } catch {
      // Sem permissão de área de transferência: caminho antigo.
      const area = document.createElement("textarea");
      area.value = url;
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      let copied = false;
      try { copied = document.execCommand("copy"); } catch { copied = false; }
      area.remove();
      return copied;
    }
  }

  async function shareNative() {
    setMessage("");
    try {
      await navigator.share({ title, text, url });
    } catch (error) {
      // Cancelar no aparelho não é erro; só avisa se falhou de verdade.
      if ((error as Error)?.name !== "AbortError") {
        setMessage(await copyLink()
          ? "Não deu para abrir o compartilhamento; o link foi copiado."
          : "Não deu para compartilhar agora. Copie o endereço da página.");
      }
    }
  }

  async function shareInfographic() {
    setBusy(true);
    setMessage("");
    try {
      const response = await apiFetch(`/api/v1/library/studies/${studyId}/share-image.png`);
      if (!response.ok) throw new Error("imagem indisponível");
      const blob = await response.blob();
      const filename = `bereia-estudo-${studyId}.png`;
      const file = new File([blob], filename, { type: "image/png" });
      const nav = navigator as Navigator & {
        canShare?: (data: ShareData) => boolean;
      };
      if (nav.share && nav.canShare?.({ files: [file] })) {
        await nav.share({ title, text: `${text}\n${url}`, files: [file] });
        return;
      }
      // Sem compartilhamento de arquivo: baixa a imagem e copia o link.
      const objectUrl = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = objectUrl;
      link.download = filename;
      link.click();
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 4000);
      setMessage(await copyLink()
        ? "Infográfico baixado e link copiado — anexe a imagem onde for compartilhar."
        : "Infográfico baixado — anexe a imagem onde for compartilhar.");
    } catch (error) {
      if ((error as Error)?.name === "AbortError") return;
      setMessage("Não foi possível gerar a imagem do infográfico agora.");
    } finally {
      setBusy(false);
    }
  }

  const whatsappUrl = `https://wa.me/?text=${encodeURIComponent(`${text}\n${url}`)}`;
  const facebookUrl = `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(url)}`;

  if (compact) {
    return (
      <div className="library-share-compact">
        <button
          type="button"
          className="share-button library-share-toggle"
          aria-expanded={menuOpen}
          aria-haspopup="true"
          aria-label={`Compartilhar: ${title}`}
          onClick={() => setMenuOpen((open) => !open)}
          onKeyDown={(event) => { if (event.key === "Escape") setMenuOpen(false); }}
        >
          <svg className="share-icon" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M12 3v13" /><path d="m7 8 5-5 5 5" /><path d="M5 15v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4" /></svg>
        </button>
        {menuOpen && (
          <div className="library-share-menu" role="group" aria-label={`Compartilhar: ${title}`}>
            {canNativeShare && (
              <button type="button" className="share-button share-button-native" onClick={() => { setMenuOpen(false); void shareNative(); }}>
                Compartilhar…
              </button>
            )}
            <a className="share-button share-button-whatsapp" href={whatsappUrl}
               target="_blank" rel="noopener noreferrer" onClick={() => setMenuOpen(false)}>WhatsApp</a>
            <a className="share-button share-button-facebook" href={facebookUrl}
               target="_blank" rel="noopener noreferrer" onClick={() => setMenuOpen(false)}>Facebook</a>
            <button type="button" className="share-button" onClick={async () => {
              setMenuOpen(false);
              setMessage(await copyLink() ? "Link copiado." : "Não deu para copiar o link.");
            }}>
              Copiar link
            </button>
          </div>
        )}
        {message && <p role="status" className="share-study-message">{message}</p>}
      </div>
    );
  }

  return (
    <div className="share-study">
      <span className="share-study-label">Compartilhar</span>
      <div className="share-study-actions">
        {canNativeShare && (
          <button type="button" className="share-button share-button-native" onClick={shareNative}>
            Compartilhar…
          </button>
        )}
        <a className="share-button share-button-whatsapp" href={whatsappUrl}
           target="_blank" rel="noopener noreferrer">WhatsApp</a>
        <a className="share-button share-button-facebook" href={facebookUrl}
           target="_blank" rel="noopener noreferrer">Facebook</a>
        <button type="button" className="share-button" onClick={async () =>
          setMessage(await copyLink() ? "Link copiado." : "Não deu para copiar o link.")}>
          Copiar link
        </button>
        {!compact && canDownload && (
          <button type="button" className="share-button share-button-infographic"
                  disabled={busy} onClick={shareInfographic}>
            {busy ? "Gerando imagem…" : "Infográfico (imagem)"}
          </button>
        )}
      </div>
      {message && <p role="status" className="share-study-message">{message}</p>}
    </div>
  );
}
