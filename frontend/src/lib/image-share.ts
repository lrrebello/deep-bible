// Compartilhar/baixar ilustração sem cair na tela de arquivo do iOS.
//
// As ilustrações do Bereia são servidas em WebP. No iPhone (principalmente
// no PWA instalado), compartilhar ou baixar o WebP cru abre a tela de
// arquivo do sistema ("Abrir com WhatsApp / Mais...") sem caminho de
// volta para o estudo. Por isso a imagem é sempre convertida para JPEG
// via canvas antes de sair: Web Share com arquivo JPEG quando o aparelho
// suporta, download do JPEG como fallback — nunca navegação para o
// arquivo original.

export function jpegFileName(title?: string): string {
  const base = (title || "bereia-imagem")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 60);
  return `${base || "bereia-imagem"}.jpg`;
}

type CanvasConverter = (blob: Blob) => Promise<Blob>;

// Converte qualquer imagem (WebP, PNG, JPEG) para JPEG desenhando num
// canvas, com fundo branco para transparência não virar preto.
export async function convertImageBlobToJpeg(blob: Blob): Promise<Blob> {
  const bitmap = await loadBitmap(blob);
  try {
    const canvas = document.createElement("canvas");
    canvas.width = bitmap.width;
    canvas.height = bitmap.height;
    const context = canvas.getContext("2d");
    if (!context) throw new Error("canvas indisponível");
    context.fillStyle = "#ffffff";
    context.fillRect(0, 0, canvas.width, canvas.height);
    context.drawImage(bitmap.source, 0, 0);
    const jpeg = await new Promise<Blob | null>((resolve) =>
      canvas.toBlob(resolve, "image/jpeg", 0.92),
    );
    if (!jpeg || jpeg.type !== "image/jpeg") throw new Error("conversão para JPEG falhou");
    return jpeg;
  } finally {
    bitmap.close?.();
  }
}

async function loadBitmap(
  blob: Blob,
): Promise<{ source: CanvasImageSource; width: number; height: number; close?: () => void }> {
  if (typeof createImageBitmap === "function") {
    const bitmap = await createImageBitmap(blob);
    return { source: bitmap, width: bitmap.width, height: bitmap.height, close: () => bitmap.close() };
  }
  const objectUrl = URL.createObjectURL(blob);
  try {
    const image = await new Promise<HTMLImageElement>((resolve, reject) => {
      const img = new Image();
      img.onload = () => resolve(img);
      img.onerror = () => reject(new Error("não consegui ler a imagem"));
      img.src = objectUrl;
    });
    return { source: image, width: image.naturalWidth, height: image.naturalHeight };
  } finally {
    URL.revokeObjectURL(objectUrl);
  }
}

export async function fetchImageAsJpegFile(
  url: string,
  title?: string,
  convert: CanvasConverter = convertImageBlobToJpeg,
): Promise<File> {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`imagem indisponível (${response.status})`);
  const original = await response.blob();
  const jpeg = await convert(original);
  return new File([jpeg], jpegFileName(title), { type: "image/jpeg" });
}

export function downloadFile(file: File): void {
  const objectUrl = URL.createObjectURL(file);
  const link = document.createElement("a");
  link.href = objectUrl;
  link.download = file.name;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(objectUrl), 4000);
}

export type ShareImageResult = "shared" | "downloaded" | "cancelled";

type ShareNavigator = {
  canShare?: (data: ShareData) => boolean;
  share?: (data: ShareData) => Promise<void>;
};

// Compartilha o arquivo JPEG pelo Web Share; sem suporte (ou se o iOS
// recusar por ter perdido o gesto do toque durante a conversão), baixa o
// JPEG. Nunca compartilha a URL do WebP nem navega para ele.
export async function shareOrDownloadImage(
  options: { url: string; title: string; text?: string },
  deps: { convert?: CanvasConverter; nav?: ShareNavigator; download?: (file: File) => void } = {},
): Promise<ShareImageResult> {
  const file = await fetchImageAsJpegFile(options.url, options.title, deps.convert);
  const nav = deps.nav ?? (typeof navigator !== "undefined" ? navigator : undefined);
  if (nav?.share && nav.canShare?.({ files: [file] })) {
    try {
      await nav.share({ files: [file], title: options.title, text: options.text || options.title });
      return "shared";
    } catch (error) {
      if ((error as Error)?.name === "AbortError") return "cancelled";
      // Cai para o download em JPEG em vez de deixar o leitor preso.
    }
  }
  (deps.download ?? downloadFile)(file);
  return "downloaded";
}

export async function downloadImageAsJpeg(
  options: { url: string; title: string },
  deps: { convert?: CanvasConverter; download?: (file: File) => void } = {},
): Promise<void> {
  const file = await fetchImageAsJpegFile(options.url, options.title, deps.convert);
  (deps.download ?? downloadFile)(file);
}
