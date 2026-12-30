"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { apiFetch, getAccessToken, resolveApiUrl } from "@/lib/api";
import { AppHeader } from "@/components/layout/app-header";

// Manutenção da biblioteca palavra→emoji/imagem dos jogos infantis
// (paridade com o Ecclesia Kids): é esta tabela que completa a memória
// e alimenta caça-palavras, cruzadas, forca e quem sou eu a partir das
// palavras concretas de cada história. Palavra nova sem emoji/imagem
// entra na memória com a inicial grande até ganhar visual aqui —
// trocar o emoji ou subir imagem vale para todos os estudos, sem
// mexer em estudo nenhum. Acesso editorial (studies.manage no backend).

type WordImage = {
  id: number;
  word: string;
  emoji: string | null;
  image_url: string | null;
  is_active: boolean;
};

function detailOf(data: any, fallback: string): string {
  if (typeof data?.detail === "string" && data.detail) return data.detail;
  if (Array.isArray(data?.detail) && data.detail[0]?.msg) return String(data.detail[0].msg);
  return fallback;
}

function normalizeItem(row: any): WordImage {
  return {
    id: Number(row?.id),
    word: String(row?.word ?? ""),
    emoji: row?.emoji ? String(row.emoji) : null,
    image_url: row?.image_url ? String(row.image_url) : null,
    is_active: row?.is_active ?? row?.active ?? row?.enabled ?? true,
  };
}

export default function PalavrasKidsPage() {
  const [items, setItems] = useState<WordImage[]>([]);
  const [search, setSearch] = useState("");
  const [newWord, setNewWord] = useState("");
  const [newEmoji, setNewEmoji] = useState("");
  const [emojiDrafts, setEmojiDrafts] = useState<Record<number, string>>({});
  const [loading, setLoading] = useState(true);
  const [busyAction, setBusyAction] = useState<string | null>(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    const response = await apiFetch("/api/v1/editorial/word-images");
    const data = await response.json().catch(() => null);
    if (!response.ok) {
      throw new Error(detailOf(data, "Não foi possível carregar a biblioteca de palavras."));
    }
    const rows = Array.isArray(data) ? data : data?.items ?? [];
    setItems(rows.map(normalizeItem).filter((item: WordImage) => item.word));
  }, []);

  useEffect(() => {
    if (!getAccessToken()) {
      window.location.replace("/login");
      return;
    }
    load()
      .catch((reason) => setError(reason instanceof Error
        ? reason.message : "Falha ao carregar a biblioteca de palavras."))
      .finally(() => setLoading(false));
  }, [load]);

  const filtered = useMemo(() => {
    const term = search.trim().toLocaleLowerCase("pt-BR");
    if (!term) return items;
    return items.filter((item) =>
      item.word.toLocaleLowerCase("pt-BR").includes(term)
      || (item.emoji ?? "").includes(term));
  }, [items, search]);

  async function run(action: string, work: () => Promise<string>) {
    if (busyAction) return;
    setBusyAction(action);
    setMessage("");
    setError("");
    try {
      setMessage(await work());
      await load();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Erro inesperado.");
    } finally {
      setBusyAction(null);
    }
  }

  async function request(path: string, init: RequestInit, fallback: string) {
    const response = await apiFetch(path, init);
    const data = response.status === 204 ? null : await response.json().catch(() => null);
    if (!response.ok) throw new Error(detailOf(data, fallback));
    return data;
  }

  function create() {
    const word = newWord.trim();
    if (!word) { setError("Escreva a palavra para incluir na biblioteca."); return; }
    void run("create", async () => {
      await request("/api/v1/editorial/word-images", {
        method: "POST",
        body: JSON.stringify({ word, emoji: newEmoji.trim() || null }),
      }, "Não foi possível incluir a palavra.");
      setNewWord("");
      setNewEmoji("");
      return `Palavra “${word}” incluída na biblioteca dos jogos.`;
    });
  }

  function saveEmoji(item: WordImage) {
    const emoji = (emojiDrafts[item.id] ?? item.emoji ?? "").trim();
    void run(`emoji-${item.id}`, async () => {
      await request(`/api/v1/editorial/word-images/${item.id}`, {
        method: "PATCH",
        body: JSON.stringify({ emoji: emoji || null }),
      }, "Não foi possível salvar o emoji.");
      return `Emoji de “${item.word}” atualizado.`;
    });
  }

  function toggleActive(item: WordImage) {
    void run(`active-${item.id}`, async () => {
      await request(`/api/v1/editorial/word-images/${item.id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_active: !item.is_active }),
      }, "Não foi possível mudar o estado da palavra.");
      return item.is_active
        ? `“${item.word}” desativada: sai dos jogos até ser reativada.`
        : `“${item.word}” reativada nos jogos.`;
    });
  }

  function remove(item: WordImage) {
    if (!window.confirm(`Excluir “${item.word}” da biblioteca de palavras dos jogos?`)) return;
    void run(`delete-${item.id}`, async () => {
      await request(`/api/v1/editorial/word-images/${item.id}`, {
        method: "DELETE",
      }, "Não foi possível excluir a palavra.");
      return `“${item.word}” excluída da biblioteca.`;
    });
  }

  // Upload é multipart: apiFetch forçaria JSON, então vai por XHR com
  // token e resolveApiUrl, como o upload de imagens da Central Editorial.
  function uploadImage(item: WordImage, file: File) {
    void run(`upload-${item.id}`, async () => {
      const form = new FormData();
      form.append("file", file);
      const result = await new Promise<{ ok: boolean; data: any }>((resolve, reject) => {
        const xhr = new XMLHttpRequest();
        xhr.open("POST", resolveApiUrl(`/api/v1/editorial/word-images/${item.id}/upload`));
        const token = getAccessToken();
        if (token) xhr.setRequestHeader("Authorization", `Bearer ${token}`);
        xhr.onload = () => {
          let data: any = {};
          try { data = JSON.parse(xhr.responseText || "{}"); } catch { /* resposta sem JSON */ }
          resolve({ ok: xhr.status >= 200 && xhr.status < 300, data });
        };
        xhr.onerror = () => reject(new Error(
          "Falha de rede ao enviar. Confira a conexão e tente de novo; a imagem não foi salva."));
        xhr.send(form);
      });
      if (!result.ok) {
        throw new Error(detailOf(result.data, "Não foi possível enviar esta imagem. Nada foi salvo."));
      }
      return `Imagem própria de “${item.word}” enviada — ela ganha do emoji na memória.`;
    });
  }

  return (
    <main className="admin-shell">
      <AppHeader />
      <section className="admin-heading">
        <div className="eyebrow">JOGOS INFANTIS</div>
        <h1>Palavras dos jogos Kids</h1>
        <p>
          Biblioteca palavra → emoji/imagem que completa o jogo da memória e alimenta
          caça-palavras, cruzadas, forca e quem sou eu a partir das palavras de cada
          história. Mudar aqui vale para todos os estudos, sem republicar nada.
        </p>
      </section>
      {message && <div className="admin-alert success">{message}</div>}
      {error && <div className="admin-alert" role="alert">{error}</div>}

      <section className="admin-panel">
        <div className="admin-panel-head">
          <div>
            <h2>Incluir palavra</h2>
            <p>Uma palavra concreta e desenhável (arca, pomba, oliveira). O emoji pode entrar depois.</p>
          </div>
        </div>
        <div className="child-admin-create">
          <div className="bible-field">
            <label htmlFor="palavra-kids-nova">Palavra</label>
            <input id="palavra-kids-nova" value={newWord}
              onChange={(event) => setNewWord(event.target.value)}
              placeholder="Ex.: arca" autoComplete="off" />
          </div>
          <div className="bible-field">
            <label htmlFor="palavra-kids-emoji">Emoji</label>
            <input id="palavra-kids-emoji" value={newEmoji}
              onChange={(event) => setNewEmoji(event.target.value)}
              placeholder="🚢" autoComplete="off" />
          </div>
          <button type="button" className="primary-action" onClick={create}
            disabled={busyAction !== null}>
            {busyAction === "create" ? "Incluindo…" : "Incluir palavra"}
          </button>
        </div>
      </section>

      <section className="admin-panel">
        <div className="admin-panel-head">
          <div>
            <h2>Biblioteca ({items.length})</h2>
            <p>Editar o emoji, enviar imagem própria ou desativar uma palavra dos jogos.</p>
          </div>
          <input aria-label="Buscar palavra" placeholder="Buscar palavra ou emoji"
            value={search} onChange={(event) => setSearch(event.target.value)} />
        </div>
        {loading ? (
          <p className="notice">Carregando a biblioteca…</p>
        ) : filtered.length === 0 ? (
          <p className="notice">
            {items.length ? "Nenhuma palavra encontrada para essa busca."
              : "A biblioteca ainda está vazia. Inclua a primeira palavra acima."}
          </p>
        ) : (
          <div className="child-admin-list">
            {filtered.map((item) => {
              const draft = emojiDrafts[item.id] ?? item.emoji ?? "";
              const emojiChanged = draft.trim() !== (item.emoji ?? "");
              return (
                <article key={item.id}
                  className={`child-admin-item${item.is_active ? "" : " is-inactive"}`}>
                  <div className="child-admin-visual" aria-hidden="true">
                    {item.image_url
                      ? <img src={resolveApiUrl(item.image_url)} alt="" />
                      : <span>{item.emoji || item.word.charAt(0).toUpperCase()}</span>}
                  </div>
                  <div className="child-admin-main">
                    <strong>{item.word}</strong>
                    <small>
                      {item.is_active ? "Ativa nos jogos" : "Desativada"}
                      {item.image_url ? " · imagem própria" : item.emoji ? " · emoji" : " · sem visual (inicial grande)"}
                    </small>
                  </div>
                  <div className="bible-field child-admin-emoji">
                    <label htmlFor={`palavra-kids-emoji-${item.id}`}>Emoji</label>
                    <input id={`palavra-kids-emoji-${item.id}`} value={draft}
                      onChange={(event) => setEmojiDrafts((old) => ({
                        ...old, [item.id]: event.target.value,
                      }))}
                      placeholder="Sem emoji" autoComplete="off" />
                  </div>
                  <div className="child-admin-actions">
                    <button type="button" className="secondary-action"
                      disabled={busyAction !== null || !emojiChanged}
                      onClick={() => saveEmoji(item)}>
                      Salvar emoji
                    </button>
                    <label className="secondary-action child-admin-upload">
                      Enviar imagem
                      <input type="file" accept="image/*" hidden
                        disabled={busyAction !== null}
                        onChange={(event) => {
                          const file = event.target.files?.[0];
                          event.target.value = "";
                          if (file) uploadImage(item, file);
                        }} />
                    </label>
                    <button type="button" className="secondary-action"
                      disabled={busyAction !== null} onClick={() => toggleActive(item)}>
                      {item.is_active ? "Desativar" : "Ativar"}
                    </button>
                    <button type="button" className="secondary-action"
                      disabled={busyAction !== null} onClick={() => remove(item)}>
                      Excluir
                    </button>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>
      <p className="admin-note">
        O emoji e a imagem aparecem só no jogo da memória. Nos jogos de descobrir a
        palavra (caça-palavras, cruzadas, forca e quem sou eu) eles nunca são
        mostrados, para não entregar a resposta.
      </p>
    </main>
  );
}
