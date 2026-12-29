import type { Metadata } from "next";
import Link from "next/link";
import { AppHeader } from "@/components/layout/app-header";

export const metadata: Metadata = {
  title: "Sobre o Bereia — responsável, método e contato",
  description:
    "Quem responde pelo Bereia, como os estudos são feitos e revisados, a política editorial e o canal de contato para correções e sugestões.",
};

const CONTACT_EMAIL = "bereiaapp@gmail.com";

export default function AboutPage() {
  return (
    <main className="app-shell">
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />
      <AppHeader />

      <section className="home-hero about-hero">
        <div className="eyebrow">SOBRE O BEREIA</div>
        <h1>Examinar as Escrituras, com nome e responsabilidade.</h1>
        <p>
          O Bereia é uma ferramenta de estudo bíblico em profundidade. O nome
          vem dos bereanos de Atos 17,11, que recebiam a palavra com prontidão
          e examinavam as Escrituras todos os dias para conferir se as coisas
          eram mesmo assim. Esta página diz quem responde pelo projeto, como o
          conteúdo é feito e como pedir uma correção.
        </p>
        <div className="home-actions">
          <a className="home-cta" href={`mailto:${CONTACT_EMAIL}`}>
            Escrever para {CONTACT_EMAIL}
          </a>
          <Link className="home-cta-link" href="/biblioteca">
            ou abrir a biblioteca →
          </Link>
        </div>
      </section>

      <section className="about-grid" aria-label="Responsável, método e política editorial">
        <article className="home-card about-card about-card-wide">
          <h2>Quem responde pelo Bereia</h2>
          <p>
            Eu sou <strong>Lucas Rebello</strong>, responsável pelo Bereia: pelas
            decisões do projeto, pelo que é publicado e pelas correções quando
            algo sai errado. Não assino cada estudo como se fosse autor de tudo
            o que está nele — assino a responsabilidade pelo conjunto e pelo
            método descrito abaixo.
          </p>
          <p>
            Não sou pastor nem teólogo de formação. Sou um cristão comum que
            estuda a Bíblia e quis uma ferramenta que ajudasse gente comum a
            estudar em profundidade sem precisar de formação acadêmica — e sem
            esconder onde os cristãos divergem entre si.
          </p>
        </article>

        <article className="home-card about-card">
          <h2>Como cada estudo é feito</h2>
          <ul>
            <li>
              <strong>Primeira visão que edifica:</strong> o infográfico resume a
              passagem e a verdade central dela, para quem só tem poucos minutos.
            </li>
            <li>
              <strong>Três faixas de verdade:</strong> criança, jovem e adulto,
              cada uma reescrita para a sua idade — não é o mesmo texto resumido.
            </li>
            <li>
              <strong>Aprofundamento dentro do estudo:</strong> contexto
              histórico, línguas originais quando importam, história da
              interpretação e aplicação, sem repetir a mesma coisa em cada seção.
            </li>
            <li>
              <strong>Mapa, linha do tempo e atlas</strong> com dados de
              referência curados e a incerteza marcada: lugar debatido não ganha
              pino inventado.
            </li>
            <li>
              A tradução de referência dos estudos é a ARA; o texto bíblico é
              exibido com atribuição, não copiado para dentro do estudo.
            </li>
          </ul>
        </article>

        <article className="home-card about-card">
          <h2>Uso de inteligência artificial, sem disfarce</h2>
          <ul>
            <li>
              Os estudos são <strong>gerados com ajuda de inteligência
              artificial</strong>, por partes, e passam por verificação e
              revisão editorial humana antes de qualquer publicação.
            </li>
            <li>
              As ilustrações também são geradas por IA e aprovadas
              separadamente; o sistema escreve os textos sobre as imagens.
            </li>
            <li>
              IA erra — inclusive com confiança. Por isso a revisão existe, e
              por isso o canal de correção abaixo é parte do método, não um
              enfeite.
            </li>
          </ul>
        </article>

        <article className="home-card about-card">
          <h2>Política editorial</h2>
          <ul>
            <li>
              <strong>Tradição primeiro, academia nomeada:</strong> a leitura da
              tradição cristã aparece com o seu peso; a pesquisa acadêmica entra
              como aprofundamento identificado, sem ser vendida como consenso.
            </li>
            <li>
              <strong>Divergência não se esconde:</strong> onde as tradições
              divergem, as posições principais são apresentadas com justiça e
              marcadas como debatidas.
            </li>
            <li>
              <strong>Citação só verificável:</strong> autor citado vem com obra
              e trecho localizável; paráfrase é marcada como paráfrase; atribuição
              duvidosa não entra.
            </li>
            <li>
              <strong>Fronteira da passagem respeitada:</strong> o estudo não
              importa cena nem conclusão do capítulo seguinte como se estivesse
              no texto.
            </li>
            <li>
              Medidas em unidades modernas que dá para visualizar; unidade
              antiga só em nota, com conversão e incerteza.
            </li>
          </ul>
        </article>

        <article className="home-card about-card">
          <h2>O que o Bereia não é</h2>
          <ul>
            <li>Não substitui a leitura do próprio texto bíblico.</li>
            <li>Não substitui a vida numa igreja local nem o cuidado pastoral.</li>
            <li>
              Não é palavra final sobre passagem nenhuma: é uma ferramenta para
              examinar, conferir e continuar perguntando — como os bereanos.
            </li>
          </ul>
        </article>

        <article className="home-card about-card about-card-wide" id="contato">
          <h2>Contato e correções</h2>
          <p>
            Achou um erro, uma citação que não confere, uma imagem fora do texto
            ou tem uma sugestão de passagem? Escreva para{" "}
            <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>. Se for
            correção, ajuda muito dizer qual estudo é, qual trecho e, se tiver,
            a fonte que mostra o erro. Correção confirmada entra em revisão e o
            estudo é republicado corrigido.
          </p>
          <p className="about-signature">
            <strong>Lucas Rebello</strong>
            <span>Responsável pelo Bereia · {CONTACT_EMAIL}</span>
          </p>
        </article>
      </section>

      <footer>
        <span>✦ Bereia · Bíblia em Profundidade</span>
        <span>
          Responsável: Lucas Rebello ·{" "}
          <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>
        </span>
      </footer>
    </main>
  );
}
