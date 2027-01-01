import Link from "next/link";
import { AppHeader } from "@/components/layout/app-header";
import { HomeRecentStudies } from "@/components/library/last-study-card";

export default function Home() {
  return (
    <main className="app-shell">
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />
      <AppHeader />
      <section className="home-hero">
        <div className="eyebrow">BEREIA · BÍBLIA EM PROFUNDIDADE</div>
        <h1>Estudos bíblicos examinados, não apenas gerados.</h1>
        <p>
          O Bereia monta estudos em profundidade — contexto histórico, línguas
          originais, teologia e aplicação — e confere cada parte antes de
          apresentar. O nome vem dos bereanos de Atos 17,11, que recebiam a
          palavra com prontidão e examinavam as Escrituras todos os dias para
          conferir se as coisas eram mesmo assim. É esse o método daqui:
          nenhuma afirmação sem exame, nenhuma certeza inventada.
        </p>
        <div className="home-actions">
          <Link className="home-cta" href="/biblioteca">Abrir a biblioteca</Link>
          <Link className="home-cta-link" href="/linha-do-tempo">ou explorar a linha do tempo →</Link>
        </div>
      </section>
      <HomeRecentStudies />
      <section className="home-cards" aria-label="O que dá para fazer sem conta">
        <article className="home-card">
          <h2>Sem conta, você já pode</h2>
          <ul>
            <li>Ver os estudos publicados na <Link href="/biblioteca">biblioteca</Link>: infográfico ilustrado e as abas de mapa, linha do tempo e teologia.</li>
            <li>Com uma conta gratuita, você lê também o estudo completo e baixa imagens e PDFs.</li>
            <li>Ler a Bíblia toda em um ano no <Link href="/plano-365">plano de 365 dias</Link>: passagem do dia, breve introdução, verdades práticas e o estudo aprofundado gerado por IA quando ele já existir.</li>
          <li>Começar na fé pela trilha <Link href="/primeiros-passos">Primeiros passos</Link>: 10 passos em linguagem simples para novos convertidos, com prática da semana e perguntas para discipulado.</li>
          <li>Caminhar pelo <Link href="/atlas">atlas das épocas</Link>: territórios, cidades, rotas e plantas de cidades antigas, com a incerteza marcada.</li>
            <li>Percorrer a <Link href="/linha-do-tempo">linha do tempo</Link> da história bíblica e da igreja.</li>
          </ul>
        </article>
        <article className="home-card">
          <h2>Como cada estudo é feito</h2>
          <ul>
            <li>Gerado por partes — história, literatura, teologia, línguas originais, tradições e aplicação.</li>
            <li>Cada parte é conferida por uma verificação adversarial antes da síntese.</li>
            <li>Referências validadas, divergências entre tradições declaradas e limitações ditas com honestidade.</li>
            <li>Revisão editorial humana antes de qualquer publicação.</li>
          </ul>
        </article>
        <article className="home-card">
          <h2>Quatro visões de cada passagem</h2>
          <ul>
            <li><strong>Infográfico</strong> — o panorama ilustrado, para enxergar o todo.</li>
            <li><strong>Mapa geográfico</strong> — onde as coisas aconteceram, então e hoje.</li>
            <li><strong>Linha do tempo</strong> — o período da passagem em contexto.</li>
            <li><strong>Teologia</strong> — leituras, divergências e o que está em debate.</li>
          </ul>
        </article>
      </section>
      <footer>
        <span>✦ Bereia · Bíblia em Profundidade</span>
        <span>
          Uma ferramenta de estudo — não substitui a leitura do texto bíblico.{" "}
          <Link href="/sobre">Sobre, responsável e contato</Link>
        </span>
      </footer>
    </main>
  );
}
