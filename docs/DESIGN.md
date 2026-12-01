# VÓRTICE — Documento de Design (v1)

> Uchihadam Production. Planeta Auren, onde disputas entre seis espécies se resolvem num jogo de cartas: o Vórtice.
> O jogador é um humano recém-chegado. O mundo já existe e já tem campeões, rivalidades e história; o jogador começa do zero.

Este documento define o jogo inteiro antes de construí-lo: regras do jogo de cartas, todas as coleções, boosters,
economia, cidades, torneios, NPCs, o mundo vivo e a história. As cartas vêm primeiro: o jogo de cartas tem que
ser excelente sozinho antes de o mundo ser construído em volta dele.

---

## 1. Pilares

1. **Pouca escrita, muita profundidade.** Cada carta tem no máximo 2 palavras-chave curtas, sempre com ícone.
   A complexidade vem das combinações, não de textos longos.
2. **Informação aberta, decisões difíceis.** As jogadas são abertas e em ordem; o blefe vem das Táticas
   viradas pra baixo e do Disfarce.
3. **Montar baralho importa.** Seis espécies, três arquétipos cada (18) e dezenas de combinações entre espécies.
   Nenhum baralho vence todos.
4. **Tudo que acontece na mesa é visível.** Cada regra tem um efeito visual e um som próprios:
   caçou, bloqueou, envenenou, venceu pelo número ou pela caça.
5. **Mundo vivo.** NPCs têm coleções, baralhos, ranking e agenda; o metagame muda com o tempo.

---

## 2. Regras do duelo (versão completa)

### 2.1 Baralho e mesa
- **Baralho:** 30 cartas no formato Padrão (20 no formato Rápido). No máximo 3 cópias de cada carta;
  Lendárias só 1. As espécies podem ser misturadas livremente.
- **Mão inicial:** 5 cartas. Cada rodada compra 1. A mão tem no máximo 7 cartas.
- **Cristais:** a rodada N dá N+1 cristais (2 na primeira, até 7), que se renovam a cada rodada.
  Os cristais pagam o custo das cartas.
- **Pontos:** cada carta ganha vale 1 ponto. Vence quem chegar primeiro a 15 pontos (18 na mesa de 3 ou 4 jogadores).
  Algumas Lendárias têm vitórias alternativas.

### 2.2 A rodada
1. **Início:** cada jogador ganha cristais e compra 1 carta.
2. **Preparação (secreta):** cada um pode baixar 1 carta de suporte virada pra baixo, pagando o custo:
   uma **Tática** (fica virada até você ativar), um **Artefato** (vira Relíquia na hora) ou um **Local**.
3. **Jogadas (abertas e em ordem):** quem tem a **Iniciativa** (quem venceu a última rodada) joga primeiro,
   depois os outros em sentido horário. Cada um joga **1 Ser** aberto, pagando o custo. Quem não puder pagar
   nenhum Ser joga qualquer carta virada pra baixo como **Sombra**: força 0, sem espécie, nunca é caçada.
4. **Resolução**, sempre nesta ordem, cada passo com seu efeito visual:
   1. **Entrada:** habilidades "ao jogar" dos Seres, na ordem em que foram jogados.
   2. **Táticas:** as Táticas cujo gatilho foi cumprido se revelam e agem.
   3. **Efeitos de força:** Relíquias, Locais, Vórtice, Veneno, Espelho e afins.
   4. **Caça:** a carta cuja espécie é caçada por outra carta da mesa sai da rodada, não importa o número
      (Furtiva e Camuflagem protegem; se todas forem caçadas, as caças se anulam).
   5. **Número:** entre as cartas que sobraram vence o maior número (o menor, com Eclipse).
      Empate: as cartas vão pro Vórtice, dão +1 à sua espécie e o próximo vencedor leva todas.
5. **Prêmio:** o vencedor leva todas as cartas da mesa (pontos) e pode erguer 1 delas como **Relíquia**
   (máximo 3 Relíquias). Depois resolvem os gatilhos "se vencer" e "se perder". A Iniciativa passa pro vencedor.

### 2.3 O círculo da caça
Humanos → Vael e Ossari · Vael → Ossari e Murk · Ossari → Murk e Pyrr · Murk → Pyrr e Nhul ·
Pyrr → Nhul e Humanos · Nhul → Humanos e Vael.
Cada espécie caça duas, é caçada por duas e é **neutra** com a oposta: Humanos×Murk, Vael×Pyrr, Ossari×Nhul.

### 2.4 Por que a estratégia funciona
- Quem joga por último vê tudo, mas a Iniciativa fica com quem está ganhando, e quem joga primeiro tem as
  ferramentas pra se defender: Iniciativa+, Disfarce, Táticas, Furtiva.
- Os cristais criam uma **curva**: baralhos rápidos dominam o começo, os pesados dominam o fim.
- As Relíquias criam um campo que cresce, e Derrubar, Silêncio e os Locais respondem a ele.
- O placar e as espécies de cada rival são públicos; a mão e as Táticas são secretas.

---

## 3. Tipos de carta

| Tipo | Quando | O que faz |
|---|---|---|
| **Ser** | Fase de jogadas | Força (0–12), custo (0–7), espécie, até 2 palavras-chave. A carta que disputa a rodada. |
| **Tática** | Preparação, virada pra baixo | Gatilho + efeito. Ex.: "Se sua carta for caçada: ela fica." |
| **Artefato** | Preparação | Vira Relíquia na hora. Efeito contínuo. Não dá ponto. |
| **Local** | Preparação | Muda uma regra da mesa enquanto estiver ativo (um por jogador; um novo substitui o anterior). |

Seres com ícone quadrado também podem virar Relíquia quando ganhos (seção 2.2, passo 5).

---

## 4. Palavras-chave (ícone + nome curto)

**Gatilhos:** ⟶ *Entrada* (ao jogar) · ★ *Vitória* (se vencer) · ✕ *Derrota* (se perder) ·
⊘ *Caçada* (se for caçada) · ⚔ *Caçar* (se caçar) · ◆ *Relíquia* (enquanto for Relíquia).

| Palavra | Efeito |
|---|---|
| **Furtiva** | Não pode ser caçada. |
| **Camuflagem X** | Não pode ser caçada pela espécie X. |
| **Predador** | Também caça a espécie neutra (a oposta). |
| **Contra-caça** | Se for caçada, a carta que a caçou também sai. |
| **Iniciativa +N** | +N se for a primeira carta da rodada. |
| **Emboscada +N** | +N se for a última carta da rodada. |
| **Disfarce** | Entra virada pra baixo; revela antes da Caça. |
| **Veneno N** | O maior rival perde N. |
| **Aura N** | Todos os rivais perdem N. |
| **Eclipse** | Nesta rodada vence o menor número. |
| **Espelho** | Copia o maior número da mesa. |
| **Eco** | Se perder, volta pra mão. |
| **Renascer** | Se perder, volta pro fundo do seu baralho em vez de ir pro rival. |
| **Saque N** | Se vencer, compra N. |
| **Roubo** | Se vencer, toma 1 ponto do rival que está na frente. |
| **Derrubar** | Se vencer, vira 1 Relíquia rival pra baixo. |
| **Enxame +N** | +N por Relíquia da mesma espécie no seu campo. |
| **Fúria +N** | +N se você estiver atrás no placar. |
| **Sacrifício +N** | Ao jogar, pode descartar 1 carta da mão: +N. |
| **Despertar N: X** | Ao jogar, pode pagar N cristais a mais pra ganhar X. |
| **Tributo +N** | Ao jogar, pode devolver 1 Relíquia sua ao baralho: +N. |
| **Vínculo X +N** | +N se houver outra carta da espécie X na mesa. |
| **Silêncio** | Anula as palavras-chave das outras cartas da mesa nesta rodada. |
| **Escudo** | Vence empates. |
| **Visão** | Ao jogar, vê a mão de um rival. |
| **Ressonância +N** | +N por carta da mesma espécie no Vórtice. |
| **Guardião X** (◆) | Suas cartas da espécie X não podem ser caçadas. |
| **Bênção X +N** (◆) | Suas cartas da espécie X ganham +N. |
| **Fortuna** (◆) | Quando você vencer, compre 1. |
| **Tempo** (◆) | +1 cristal por rodada. |
| **Vigia** (◆) | Você sempre joga por último. |
| **Trégua** | Nesta rodada ninguém caça. |

---

## 5. Espécies e arquétipos (18)

| Espécie | Identidade | Arquétipo 1 | Arquétipo 2 | Arquétipo 3 |
|---|---|---|---|---|
| **Humanos** | ordem, comércio, táticas | **Guarda** (Guardião, Escudo, defesa) | **Mercadores** (Saque, Fortuna, Táticas baratas) | **Capitães** (Iniciativa: fortes jogando primeiro) |
| **Vael** | cristal, luz, precisão | **Espelhos** (Espelho, cópia) | **Prisma** (Bênção Vael, números altos) | **Visão** (Visão, Vigia, informação) |
| **Ossari** | colmeia, número, trabalho | **Enxame** (cartas baratas, Enxame+) | **Sacrifício** (descartar pra crescer) | **Mineradores** (Tempo, Despertar, cristais) |
| **Murk** | pântano, truques, comércio sujo | **Veneno** (Veneno, Aura) | **Ladrões** (Roubo, Saque, roubar Relíquias) | **Ecos** (Eco, Renascer, recursão) |
| **Pyrr** | fogo, força bruta | **Fúria** (virada quando está atrás) | **Forja** (Despertar e Tributo pra números enormes) | **Demolição** (Derrubar, destruir Locais) |
| **Nhul** | vazio, mistério, controle | **Eclipse** (menor vence; cartas fracas com efeito) | **Ilusão** (Disfarce, Táticas) | **Silêncio** (anular habilidades) |

**Exemplos de baralhos de duas espécies:**
- **Muralha da Colmeia** (Humanos e Ossari): os Humanos caçam Ossari, então os Guardiões protegem os dois.
- **Veneno do Vazio** (Murk e Nhul).
- **Prisma Flamejante** (Vael e Pyrr, espécies neutras entre si).
- **Mercado Sombrio** (Humanos e Murk).
- **Eclipse Ardente** (Pyrr e Nhul).
- **Espelho de Ecos** (Vael e Murk).

**Baralhos de uma espécie só** são consistentes, mas expostos à caça; os de três espécies são flexíveis e menos estáveis.

---

## 6. Coleções (o jogo completo terá cerca de 600 cartas)

| # | Coleção | Cartas | Foco / mecânica nova | Onde aparece |
|---|---|---|---|---|
| 1 | **Porto Âmbar** (base) | 150 | Todas as palavras-chave básicas; as 6 espécies | Início do jogo |
| 2 | **Marés de Cristal** | 120 | **Maré** (efeito que muda quando o Vórtice está cheio); Vael e Murk | Cristália, Brejo |
| 3 | **Coração da Colmeia** | 120 | **Evolução** (Seres que crescem quando viram Relíquia); Ossari e Pyrr | Colmeia, Caldeira |
| 4 | **Fendas do Vazio** | 120 | **Dimensão** (cartas jogadas no Vórtice); Nhul e Humanos | Observatório, Nexo |
| 5 | **Lendas de Auren** | 90 | Campeões do passado (Lendárias), vitórias alternativas | Torneios, eventos |
| — | **Promos** | ~30 | Prêmios de torneio, cartas de NPCs famosos, versões especiais | Eventos e conquistas |

**Raridades:** Comum (moldura simples), Rara (moldura de prata), Épica (moldura de ouro trabalhada, com brilho),
Lendária (arte na carta inteira, moldura prismática e brilho animado). Quanto mais rara, mais bonita a carta.
**Versões:** Normal, **Brilhante** (borda animada, 1 a cada 20 boosters), **Assinada** (autografada por um NPC),
**Promo**.

A Coleção 1 está definida carta por carta em `data/cards/porto_ambar.json`.

### 6.1 Estilo de arte por coleção
Como num TCG de verdade, cada coleção tem a sua direção de arte (ilustradores diferentes), e a moldura acompanha:

| Coleção | Estilo da ilustração | Moldura |
|---|---|---|
| **Porto Âmbar** | Pintura digital com volume e luz de pôr do sol (cel-shading suave), cores quentes | Bronze e âmbar |
| **Marés de Cristal** | Aquarela translúcida, pinceladas visíveis, azuis e verdes frios, reflexos de água | Vidro e prata |
| **Coração da Colmeia** | Gravura art nouveau: contornos fortes, padrões hexagonais, ouro e sépia | Favos dourados |
| **Fendas do Vazio** | Arte escura de tinta e neon: fundo preto, traço de luz, contraste extremo | Obsidiana com fendas brilhando |
| **Lendas de Auren** | Pintura épica *full art* (a arte ocupa a carta inteira), luz dramática | Moldura mínima, folha dourada |
| **Promos** | Estilo livre (cada promo pode ser de um "artista convidado") | Especial por evento |

Dentro de cada coleção: Raras com fundo mais trabalhado; Lendárias sempre *full art*; versões Brilhantes
com reflexo animado sobre a arte (shader na mesa 3D).

---

## 7. Boosters e produtos

| Produto | Conteúdo | Onde |
|---|---|---|
| **Booster Padrão** | 6 cartas: 4 comuns, 1 incomum, 1 rara (a rara vira Lendária em 1 de 8) | Qualquer loja |
| **Booster de Espécie** | 6 cartas de uma espécie (mesmas chances) | Loja da cidade daquela espécie |
| **Booster de Torneio** | 10 cartas com 2 raras garantidas | Prêmio de torneio |
| **Booster Mistério** | 6 cartas de qualquer coleção, com chance de promo | Mercado negro (Brejo) |
| **Booster Brilhante** | 3 cartas, todas Brilhantes | Lojas premium (Nexo) |
| **Baralho Inicial** | 30 cartas prontas de um arquétipo (12 baralhos) | Lojas |
| **Caixa de Colecionador** | 12 boosters e 1 promo exclusiva | Nexo |

As lojas também vendem cartas avulsas. O preço varia por cidade, raridade e **metagame**: carta em alta fica cara.

---

## 8. Economia
- **Moeda:** Âmbar (₳). Vem de duelos (vitória e derrota), torneios, missões e venda de cartas.
- **Trocas** com NPCs colecionadores: cada um quer cartas específicas.
- **Apostas (Ante)** em torneios ilegais do Brejo: cada jogador aposta uma carta.

---

## 9. O mundo: Auren

### 9.1 Cidades
| Cidade | Espécie | Lugares | Torneios |
|---|---|---|---|
| **Porto Âmbar** | Humanos e todos | Cantina O Último Pote, Baú do Gulo (cartas), cais, mercado | Noite do Pote (semanal), Copa do Porto (mensal) |
| **Cristália** | Vael | Torre do Prisma, Biblioteca de Luz, Loja Facetada | Copa do Prisma (formato Espelho) |
| **Colmeia de Kherra** | Ossari | Túneis, Salão Real, Mercado das Operárias | Liga da Colmeia (melhor de 5) |
| **Brejo Profundo** | Murk | Mercado Negro, Palácio do Barão, Taverna do Lodo | Torneios Ante (aposta), Noite do Veneno |
| **Caldeira** | Pyrr | Forja de Ignar, Arena de Fogo, Fundição | Arena de Fogo (eliminatório) |
| **Observatório do Vazio** | Nhul | Plataformas flutuantes, Câmara do Eclipse | Torneio do Eclipse (Eclipse permanente) |
| **Nexo** | capital | Grande Arena, Hall dos Campeões, Bolsa de Cartas | Regional, Continental e Mundial |

### 9.2 Circuito de torneios
| Nível | Exemplo | Entrada | Pontos de ranking |
|---|---|---|---|
| Local | Noite do Pote | aberta | 5 |
| Cidade | Copa do Porto | aberta | 15 |
| **Selos dos Guardiões** | um por cidade | vencer o Guardião da cidade | — |
| **Classificatória** | eliminatórias semanais no Nexo | ranking mínimo | 20 |
| **Regional** | Nexo, a cada estação | 4 Selos ou top 64 do ranking | 50 |
| **Continental** | a cada ano | top 16 do Regional | 120 |
| **Mundial** | a cada ano | top 8 Continental + campeão anterior | 300 |

**Formatos:** Padrão (30) · Rápido (20) · Selado (abrir 6 boosters e montar na hora) ·
Draft (escolher cartas passando boosters) · Monoespécie · Rei da Mesa (4 jogadores) ·
Ante (aposta) · Eclipse (menor sempre vence) · Desafio de Lenda (contra campeões do passado).

**Ranking:** Bronze → Prata → Ouro → Cristal → Vórtice. O ranking mundial fica no **Hall dos Campeões**
e no terminal de cada loja, com todos os NPCs e o jogador.

### 9.3 O mundo vivo (simulação)
- **Calendário:** 1 dia de jogo dura cerca de 20 minutos jogando. Estações de 4 semanas; o ano tem 4 estações.
- **Cada NPC tem:** coleção, baralho atual, arquétipo preferido, nível de habilidade (afeta a IA), dinheiro,
  rotina (onde está em cada hora) e agenda de torneios.
- **Simulação fora da tela:** todo dia os NPCs duelam entre si (resolvido pelo motor de regras real, de forma
  rápida), compram boosters, trocam cartas e se inscrevem nos torneios. Às vezes não se classificam.
- **Evolução dos baralhos:** depois dos torneios, cada NPC ajusta o baralho conforme o que venceu e perdeu e
  o que está em alta (metagame). O metagame muda de estação pra estação.
- **Notícias:** o mural da cantina e o jornal "Gazeta do Vórtice" mostram resultados, o top 10 do ranking,
  cartas em alta e transferências entre equipes.
- **Memória:** NPCs lembram de você: revanche, respeito, rivalidade, pedidos de troca.

### 9.4 História do mundo (já aconteceu antes de você chegar)
- **A Guerra das Seis Luas** (há 200 anos): as espécies quase se destruíram. A Grande Trégua criou o Vórtice:
  as cartas são **cristais-memória**, fragmentos que guardam a essência de seres reais. Por isso são mágicas.
- **Campeões Mundiais** (Hall dos Campeões):

| Ano | Campeão | Espécie / baralho |
|---|---|---|
| 1 | Seraphel | Vael · Espelhos |
| 3 | Grux, o Mercador | Murk · Ladrões |
| 7 | Rainha Kherra | Ossari · Enxame (tricampeã: anos 7, 8 e 9) |
| 12 | Ignar | Pyrr · Forja |
| 15 | Aurelion Voss | Humanos · Capitães (primeiro humano campeão) |
| 18 | Nyx'thal | Nhul · Silêncio |
| 22 | Capitão Doran | Humanos · Guarda (hoje aposentado; guardião de Porto Âmbar) |
| 24 (atual) | **Selene Varr** | Vael e Nhul · Eclipse de Cristal (campeã mundial; misteriosa) |

- **Top 10 atual do ranking:** Selene Varr, Kaelos (Pyrr), Mirra Tide (Murk), Thrax-9 (Ossari),
  Yuna Hart (Humanos), Oráculo Quill (Vael), Barão do Lodo, Ignis, Velâmina, Kessa (n.º 214, sobe com você).

---

## 10. Personagens (NPCs)

### 10.1 Principais (história)
| NPC | Espécie | Papel | Baralho |
|---|---|---|---|
| **Mara** | Humana | Dona da cantina, mentora; ex-jogadora de elite | Humanos · Mercadores |
| **Kessa** | Vael | Primeira rival e amiga; sobe no ranking com você | Vael e Pyrr · Prisma Flamejante |
| **Gulo** | Murk | Mercador, dono do Baú do Gulo | Murk · Ladrões |
| **Tok-Ra** | Ossari | Engenheira, constrói o placar da cantina | Ossari e Murk · Enxame |
| **Ignis** | Pyrr | Duelista orgulhoso; entra pra Ordem do Eclipse | Pyrr e Nhul · Fúria |
| **Velâmina** | Nhul | Barwoman e vidente; sabe mais do que diz | Nhul e Murk · Ilusão |
| **Capitão Doran** | Humano | Ex-campeão mundial, Guardião de Porto Âmbar | Humanos · Guarda |
| **Selene Varr** | Vael | Campeã mundial; líder secreta da Ordem do Eclipse | Vael e Nhul · Eclipse de Cristal |

### 10.2 Guardiões (um Selo por cidade)
Capitão Doran (Porto Âmbar) · Oráculo Quill (Cristália) · Rainha Kherra (Colmeia) · Barão do Lodo (Brejo) ·
Ignar (Caldeira) · Leviatã (Observatório).

### 10.3 População
- Cerca de 120 NPCs com nome em todas as cidades, gerados a partir de modelos: jogador casual, competitivo,
  colecionador, lojista, juiz de torneio, torcedor e contrabandista.
- Cada um tem personalidade (agressivo, cauteloso, blefador), arquétipo preferido e habilidade de 1 a 10.
- Cerca de 30 jogadores profissionais disputam o circuito e aparecem no ranking com histórico.

---

## 11. História do jogador

**Premissa:** você chega a Porto Âmbar num cargueiro, sem cartas e sem nome. Em 7 dias começa a Copa do Porto.

- **Ato 1 · Porto Âmbar:**
  - Mara te ensina e Kessa vira sua rival-amiga.
  - Você disputa a Noite do Pote e a Copa do Porto.
  - Cartas raras começam a sumir das lojas: alguém está **drenando cristais-memória**.
- **Ato 2 · A Jornada dos Selos:**
  - Você viaja pelas cidades, vence os Guardiões e descobre a **Ordem do Eclipse**, que coleciona Lendárias
    pra reabrir o Vórtice original e reescrever as memórias de Auren.
  - Ignis entra pra Ordem.
- **Ato 3 · O Nexo:**
  - Classificatórias, Regional e Continental.
  - Selene Varr é revelada como líder da Ordem.
  - A final do Mundial acontece dentro do Vórtice; sua primeira carta, criada da sua memória, desperta como
    a primeira **Lendária Humana**.
- **Pós-jogo:** você é campeão(ã) e precisa defender o título. Há Desafios de Lenda contra os campeões do
  passado, completar a coleção, criar seu próprio torneio e o mundo segue vivo.

**Cutscenes** (fase posterior):
- Chegada ao porto.
- Primeira carta.
- A Copa do Porto.
- Encontro com Selene.
- Ignis troca de lado.
- Cada Selo.
- Revelação da Ordem.
- A final no Vórtice.
- Epílogo.

---

## 12. Etapas de construção

| Etapa | Entrega |
|---|---|
| **A · Jogo de cartas** (agora) | Motor de regras completo, Coleção 1 (150 cartas), montagem de baralho, IA por arquétipo, simulador de equilíbrio, tutorial |
| B · Coleção e economia | Boosters, lojas, Âmbar, trocas, coleção do jogador |
| C · Porto Âmbar vivo | Calendário, rotinas de NPCs, torneios locais, ranking e Gazeta |
| D · Mundo | Outras cidades, Guardiões, circuito completo, viagens |
| E · História | Cutscenes, dublagem/texto, atos 1–3 |
| F · Coleções 2–5 | Mais cartas e mecânicas novas |

---

## 13. Música (de verdade, sem sintetizador)

Cada lugar e cada momento tem tema próprio, composto ou licenciado. Nada de música sintetizada no jogo final.

| Faixa | Clima | Instrumentação |
|---|---|---|
| Tema principal "Vórtice" | épico e esperançoso | orquestra, coro, harpa de cristal |
| Porto Âmbar (dia/noite) | acolhedor, portuário | violão, acordeão, flauta, percussão leve |
| Cantina O Último Pote | lounge animado | contrabaixo, piano, metais suaves |
| Loja de boosters | curiosidade, brilho | marimba, sinos, pizzicato |
| Duelo casual | concentração com groove | percussão, baixo, sintetizador analógico só como cor |
| Duelo de torneio | tensão crescente | cordas em ostinato, tambores |
| Duelo de Guardião (um por espécie) | identidade de cada espécie | Vael: celesta e coro · Ossari: percussão de madeira · Murk: clarinete e banjo · Pyrr: taikos e metais · Nhul: coro etéreo e glass harp · Humanos: metais heroicos |
| Final do Mundial | clímax | orquestra completa e coro |
| Vitória / derrota | jingles curtos | metais / piano |
| Cutscenes | trilhas próprias por cena | orquestra |
| Créditos | tema principal em versão emocional | piano e cordas |

**Como obter:**
1. Bibliotecas profissionais com licença pra jogos (CC0 ou CC-BY com crédito).
2. Compositor contratado pros temas principais.

Neste ambiente, baixar de sites externos depende de liberar o acesso. Até lá, a música atual é provisória e
será substituída.

---

## 14. Personagens e mundo (visual)

- **Personagens:** modelos 3D estilizados e carismáticos, com rosto expressivo, silhueta reconhecível e roupa
  da cultura de cada espécie. Animações de fala, emoção, comemoração, derrota e tique pessoal (ex.: Gulo conta
  moedas, Kessa gira um cristal). Os bonecos genéricos atuais serão substituídos.
- **Cidades exploráveis:** entrar em lojas, cantinas, arenas e casas.
- **Lojas de booster:** prateleiras de produtos, uma bancada de abrir boosters com animação, e mesas com NPCs
  jogando que aceitam desafio.
- **Abrir booster:** animação dedicada, com as cartas saltando uma a uma, a rara por último com brilho e som
  especial, e as Brilhantes com efeito holográfico.
- **Cutscenes:** abertura cinematográfica longa (chegada a Auren); marcos a cada ato; final épico dentro do
  Vórtice com epílogo e créditos.
