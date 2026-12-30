import type { Metadata } from "next";
import {
  CHILD_GAME_LABELS, isChildGameKey, sanitizeChildResult,
} from "@/lib/child-games";
import { StudyPageClient } from "./study-page-client";

// Metadados Open Graph do estudo publicado: é o cartão que o Facebook
// (e o WhatsApp) monta ao compartilhar o link — título, descrição e a
// imagem do infográfico em 1200x630. Rascunho/inexistente não vaza
// nada: metadado genérico e fora dos índices.
const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL
  || process.env.BEREIA_PUBLIC_URL
  || "https://bereia.hopto.org").replace(/\/$/, "");

function backendBaseUrl(): string {
  if (process.env.BEREIA_BACKEND_URL) return process.env.BEREIA_BACKEND_URL.replace(/\/$/, "");
  const configured = process.env.NEXT_PUBLIC_API_URL?.trim().replace(/\/$/, "");
  // NEXT_PUBLIC_API_URL absoluto aponta para a API; relativo (/api) é o
  // proxy do Caddy, que o servidor não alcança por esse caminho — em
  // produção o backend escuta em 127.0.0.1:8001 (atualizar-producao.sh).
  if (configured && /^https?:\/\//.test(configured)) {
    return configured.replace(/\/api$/, "");
  }
  return "http://127.0.0.1:8001";
}

type PublishedStudy = {
  title?: string;
  passage_label?: string;
  content?: { title?: string; subtitle?: string; summary?: string };
};

async function fetchPublishedStudy(id: string): Promise<PublishedStudy | null> {
  if (!/^\d+$/.test(id)) return null;
  try {
    const response = await fetch(
      `${backendBaseUrl()}/api/v1/library/studies/${id}`,
      { next: { revalidate: 300 } });
    if (!response.ok) return null;
    return await response.json() as PublishedStudy;
  } catch {
    return null;
  }
}

export async function generateMetadata(
  { params, searchParams }: {
    params: Promise<{ id: string }>;
    searchParams: Promise<Record<string, string | string[] | undefined>>;
  },
): Promise<Metadata> {
  const { id } = await params;
  const query = await searchParams;
  const study = await fetchPublishedStudy(id);
  if (!study) {
    return {
      title: "Estudo",
      robots: { index: false, follow: false },
    };
  }
  const title = study.content?.title || study.title || "Estudo bíblico";
  const passage = study.passage_label;
  const heading = passage ? `${passage} — ${title}` : title;
  const rawDescription = study.content?.summary || study.content?.subtitle
    || "Estudo bíblico examinado com rigor no Bereia — Bíblia em Profundidade.";
  const description = rawDescription.replace(/\s+/g, " ").trim().slice(0, 200);
  const imageUrl = `${SITE_URL}/api/v1/library/studies/${id}/share-image.png?formato=og`;
  // Link de jogo infantil compartilhado (?jogo=caca&resultado=...): a
  // prévia do Facebook/WhatsApp conta o jogo e o resultado, com a
  // mesma imagem do estudo. Jogo inválido ou resultado sujo não entra:
  // resultado é texto de quem compartilhou, vai sanitizado e curto.
  const gameParam = Array.isArray(query.jogo) ? query.jogo[0] : query.jogo;
  const game = isChildGameKey(gameParam) ? gameParam : null;
  const resultParam = Array.isArray(query.resultado) ? query.resultado[0] : query.resultado;
  const result = game ? sanitizeChildResult(resultParam, 120) : "";
  const gameHeading = game ? `🎉 ${CHILD_GAME_LABELS[game]} — ${heading}` : heading;
  const gameDescription = game
    ? [result, `Leia a história “${title}” e jogue também no Bereia.`]
        .filter(Boolean).join(" ").slice(0, 200)
    : description;
  return {
    metadataBase: new URL(SITE_URL),
    title: gameHeading,
    description: gameDescription,
    alternates: { canonical: `/estudo/${id}` },
    openGraph: {
      title: gameHeading,
      description: gameDescription,
      url: game ? `/estudo/${id}?jogo=${game}` : `/estudo/${id}`,
      siteName: "Bereia — Bíblia em Profundidade",
      locale: "pt_BR",
      type: "article",
      images: [{
        url: imageUrl,
        width: 1200,
        height: 630,
        alt: game
          ? `${CHILD_GAME_LABELS[game]} da história ${heading}, do Bereia`
          : `Infográfico do estudo ${heading}, do Bereia`,
      }],
    },
    twitter: {
      card: "summary_large_image",
      title: gameHeading,
      description: gameDescription,
      images: [imageUrl],
    },
  };
}

export default function StudyPage() {
  return <StudyPageClient />;
}
