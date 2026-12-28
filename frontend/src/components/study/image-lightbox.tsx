"use client";

import { useEffect, useRef, useState } from "react";
import { downloadImageAsJpeg, shareOrDownloadImage } from "@/lib/image-share";

export type LightboxImage = { url: string; title: string; caption?: string };

// Visualizador de imagem em tela cheia: clicar numa ilustração do estudo
// amplia de verdade (pinça, arrastar, botões), com legenda de sentido,
// baixar e compartilhar a imagem — pedido do Lucas em 2026-12-24, depois
// de mandar imagem na mão para o filho porque o sistema não abria.
export function ImageLightbox({ image, onClose, canDownload = true, loginHref = "/login" }: { image: LightboxImage; onClose: () => void; canDownload?: boolean; loginHref?: string }) {
  const [scale, setScale] = useState(1);
  const [offset, setOffset] = useState({ x: 0, y: 0 });
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const pointers = useRef(new Map<number, { x: number; y: number }>());
  const gesture = useRef<{ dist: number; scale: number; mid: { x: number; y: number }; offset: { x: number; y: number } } | null>(null);
  const closeRef = useRef<HTMLButtonElement | null>(null);
  const lastTap = useRef(0);

  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null;
    closeRef.current?.focus();
    const oldOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") onClose();
      if (event.key === "+" || event.key === "=") zoom(1.35);
      if (event.key === "-") zoom(1 / 1.35);
      if (event.key === "0") reset();
    }
    window.addEventListener("keydown", onKey);
    return () => {
      document.body.style.overflow = oldOverflow;
      window.removeEventListener("keydown", onKey);
      previous?.focus?.();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [onClose]);

  function clampScale(value: number) { return Math.min(5, Math.max(1, value)); }
  function apply(nextScale: number, nextOffset = offset) {
    const s = clampScale(nextScale);
    setScale(s);
    setOffset(s <= 1 ? { x: 0, y: 0 } : nextOffset);
  }
  function zoom(factor: number) { apply(scale * factor); }
  function reset() { setScale(1); setOffset({ x: 0, y: 0 }); }

  function onPointerDown(event: React.PointerEvent) {
    (event.target as HTMLElement).setPointerCapture?.(event.pointerId);
    pointers.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
    const pts = [...pointers.current.values()];
    if (pts.length === 2) {
      gesture.current = {
        dist: Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y),
        scale,
        mid: { x: (pts[0].x + pts[1].x) / 2, y: (pts[0].y + pts[1].y) / 2 },
        offset,
      };
    } else if (pts.length === 1) {
      gesture.current = { dist: 0, scale, mid: pts[0], offset };
      const now = Date.now();
      if (now - lastTap.current < 320) { scale > 1 ? reset() : apply(2.2); lastTap.current = 0; }
      else lastTap.current = now;
    }
  }
  function onPointerMove(event: React.PointerEvent) {
    if (!pointers.current.has(event.pointerId) || !gesture.current) return;
    pointers.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
    const pts = [...pointers.current.values()];
    const g = gesture.current;
    if (pts.length === 2 && g.dist > 0) {
      const dist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
      const mid = { x: (pts[0].x + pts[1].x) / 2, y: (pts[0].y + pts[1].y) / 2 };
      apply(g.scale * (dist / g.dist), { x: g.offset.x + mid.x - g.mid.x, y: g.offset.y + mid.y - g.mid.y });
    } else if (pts.length === 1 && scale > 1) {
      setOffset({ x: g.offset.x + pts[0].x - g.mid.x, y: g.offset.y + pts[0].y - g.mid.y });
    }
  }
  function onPointerUp(event: React.PointerEvent) {
    pointers.current.delete(event.pointerId);
    const pts = [...pointers.current.values()];
    gesture.current = pts.length === 1 ? { dist: 0, scale, mid: pts[0], offset } : null;
  }

  // Compartilhar/baixar sempre em JPEG convertido (image-share.ts): o
  // WebP cru abre a tela de arquivo do iOS sem volta para o estudo.
  async function share() {
    setNotice("");
    setBusy(true);
    try {
      const result = await shareOrDownloadImage({ url: image.url, title: image.title, text: image.caption || image.title });
      if (result === "downloaded") setNotice("Imagem baixada em JPEG — anexe onde for compartilhar.");
    } catch {
      setNotice("Não consegui preparar a imagem agora; tente de novo.");
    } finally {
      setBusy(false);
    }
  }

  async function download() {
    setNotice("");
    setBusy(true);
    try {
      await downloadImageAsJpeg({ url: image.url, title: image.title });
      setNotice("Imagem baixada em JPEG.");
    } catch {
      setNotice("Não consegui baixar a imagem agora; tente de novo.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="image-lightbox" role="dialog" aria-modal="true" aria-label={image.title || "Imagem ampliada"} onClick={onClose}>
      <div className="image-lightbox-bar" onClick={(event) => event.stopPropagation()}>
        <button ref={closeRef} type="button" className="image-lightbox-close" onClick={onClose} aria-label="Fechar imagem ampliada">← Voltar</button>
        <div className="image-lightbox-tools">
          <button type="button" onClick={() => zoom(1 / 1.35)} aria-label="Diminuir zoom" disabled={scale <= 1}>−</button>
          <button type="button" onClick={reset} aria-label="Voltar ao tamanho normal">{Math.round(scale * 100)}%</button>
          <button type="button" onClick={() => zoom(1.35)} aria-label="Aumentar zoom" disabled={scale >= 5}>+</button>
          {canDownload ? <>
            <button type="button" onClick={download} disabled={busy} aria-label="Baixar imagem">Baixar</button>
            <button type="button" onClick={share} disabled={busy} aria-label="Compartilhar imagem">{busy ? "Preparando…" : "Compartilhar"}</button>
          </> : <a href={loginHref}>Entrar para baixar</a>}
        </div>
      </div>
      <div
        className="image-lightbox-stage"
        onClick={(event) => event.stopPropagation()}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={onPointerUp}
        onPointerCancel={onPointerUp}
        onWheel={(event) => { if (event.ctrlKey || event.metaKey) { event.preventDefault(); zoom(event.deltaY < 0 ? 1.12 : 1 / 1.12); } }}
      >
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={image.url}
          alt={image.title || "Ilustração do estudo, sem texto"}
          draggable={false}
          style={{ transform: `translate(${offset.x}px, ${offset.y}px) scale(${scale})`, cursor: scale > 1 ? "grab" : "zoom-in" }}
        />
      </div>
      {(image.caption || notice) && (
        <p className="image-lightbox-caption" onClick={(event) => event.stopPropagation()}>
          {notice || image.caption}
        </p>
      )}
    </div>
  );
}
