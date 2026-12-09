"use client";

type Props = {
  reference: string;
  translation?: string;
  expanded: boolean;
  onToggle: () => void;
};

/** Faixa compacta exibida no lugar do seletor depois que o estudo é carregado. */
export function PassageSummaryBar({ reference, translation, expanded, onToggle }: Props) {
  return (
    <div className="passage-bar" role="region" aria-label="Passagem em estudo">
      <div className="passage-bar-info">
        <span className="passage-bar-label">PASSAGEM</span>
        <strong className="passage-bar-reference">{reference}</strong>
        {translation && <span className="passage-bar-translation">{translation}</span>}
      </div>
      <button type="button" className="passage-bar-button" aria-expanded={expanded} aria-controls="selecao-biblica" onClick={onToggle}>
        {expanded ? "Fechar seletor" : "Alterar passagem"}
      </button>
    </div>
  );
}
