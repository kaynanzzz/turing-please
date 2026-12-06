# Turing, Please

**Departamento de Verificação Algorítmica** — protótipo de jogo educacional sobre **Decidibilidade** em Teoria da Computação.

> Você é um Inspetor de Algoritmos. Fichas com autômatos, algoritmos e problemas de decisão chegam à sua mesa.
> Para cada uma, aplique o carimbo certo: **DECIDÍVEL / PARA** (verde) ou **LOOP / INDECIDÍVEL** (vermelho).

[![Jogar](https://img.shields.io/badge/jogar-no%20navegador-60ff82?style=for-the-badge)](https://kaynanzzz.github.io/turing-please/)
![Protótipo](https://img.shields.io/badge/status-prot%C3%B3tipo%20v0.1-f0be50?style=for-the-badge)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-blue?style=for-the-badge)

<p align="center">
  <img src="docs/img/01-tela-inicial.png" alt="Tela inicial do jogo" width="780">
</p>

## Sobre o projeto

O jogo foi desenvolvido para o Seminário de Teoria da Computação como **proposta de gamificação** para o ensino de decidibilidade. A mecânica é inspirada em *Papers, Please*: em vez de checar passaportes, o jogador inspeciona problemas computacionais e decide se existe um algoritmo que sempre para e responde corretamente.

**Este é um protótipo.** Ele ainda **não foi validado com usuários**; os resultados de aprendizagem precisam ser avaliados (veja [Avaliação](#avaliação-e-limitações)).

### O que o jogador aprende

- Todo **DFA** para após |w| passos, logo **A_DFA** é decidível.
- **E_DFA** é decidível por busca em grafo (estado final alcançável?).
- **A_CFG** é decidível (algoritmo CYK / forma normal de Chomsky).
- Laços com limite constante sempre terminam; laços sem garantia de parada não têm como ser decididos em geral.
- **EQ_TM** é indecidível (redução de A_TM; Teorema de Rice).
- **A_TM / Problema da Parada** é indecidível, por diagonalização (a Máquina D).

## Capturas de tela

| Ficha de inspeção | Relatório com explicação |
|:--:|:--:|
| ![Ficha](docs/img/02-ficha-dfa.png) | ![Relatório](docs/img/03-relatorio.png) |

| O paradoxo da Máquina D | Modo apresentação (votação da plateia) |
|:--:|:--:|
| ![Paradoxo](docs/img/04-paradoxo.png) | ![Apresentação](docs/img/07-modo-apresentacao.png) |

| Seção Conhecimento | Quiz de verificação | No celular |
|:--:|:--:|:--:|
| ![Conhecimento](docs/img/05-conhecimento.png) | ![Quiz](docs/img/06-quiz.png) | <img src="docs/img/08-celular.png" width="200" alt="Celular"> |

## Como jogar

1. Abra o jogo (computador ou celular).
2. Leia a ficha e consulte o **Manual do Inspetor** (abas: DFAs, Loops, CFGs e Turing).
3. Carimbe: **verde** = decidível / para; **vermelho** = loop / indecidível.
4. Leia o relatório: ele explica o porquê da resposta. Acertos dão créditos; erros custam créditos e geram infrações.
5. Na **ficha 8**, qualquer carimbo causa o **paradoxo lógico**. É a prova do Problema da Parada vivida como jogo.

### Modos de jogo

| Modo | Descrição |
|---|---|
| **Turno clássico** | 8 fichas, 10 minutos, 3 infrações = demissão, bônus de combo, dicas custam 20 créditos. |
| **Modo apresentação** | Sem timer e sem demissão. Votação da plateia (PARA × LOOP), cronômetro de 10 s, dicas livres, navegação entre fichas e QR code. Sequência curta (fichas 1, 4, 6, 7, 8) ou completa. |

### Seção Conhecimento

Menu inicial → **Conhecimento**. Conteúdo em linguagem simples, com exemplos, do básico ao avançado: Conhecimento Prévio (alfabeto, cadeia, linguagem, problema de decisão, DFA com simulador interativo) e Conhecimento do Tema em 4 níveis, além do mapa *ficha ↔ teoria*, dúvidas frequentes, **quiz de 6 questões** e referências.

### Controles

| Ação | Teclado | Toque/mouse |
|---|---|---|
| Carimbo verde / vermelho | `1` / `2` (ou `V` / `L`) | botões grandes |
| Dica | `H` | botão 💡 |
| Abas do manual | `←` `→` | abas / botão 📖 (celular) |
| Votos da plateia | `A` / `D`, zerar `S`, cronômetro `Espaço` | painel *Plateia* |
| Mudar de ficha (apresentação) | `PgUp` / `PgDn` | botões ◀ ▶ |
| QR code | `Q` | botão 📱 |
| Som / tela cheia | `M` / `F` | botões |
| Voltar ao menu | `Esc` duas vezes | ☰ Menu |

## Executar localmente

**Versão web** (recomendada): é um único arquivo. Basta abrir `index.html` no navegador, sem instalar nada.

```bash
# opcional: servir localmente
python -m http.server 8000      # depois acesse http://localhost:8000
```

**Versão desktop (Python/pygame)**, o protótipo original, com o turno clássico e o modo apresentação (não inclui Conhecimento, quiz e QR code, que existem só na versão web):

```bash
cd desktop
pip install -r requirements.txt
python turing_please.py
```

No Windows, se `pip` não for reconhecido, use `py -m pip install pygame` e `py turing_please.py`.

## Como publicar

### GitHub Pages (gratuito)

1. Envie este repositório ao GitHub.
2. Em **Settings → Pages**, selecione **Deploy from a branch**, branch `main`, pasta `/ (root)`.
3. Após cerca de 1 minuto, o jogo estará em `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`.

### Vercel (alternativa)

Em [vercel.com](https://vercel.com), clique em **Add New → Project**, importe o repositório e faça o deploy (nenhuma configuração é necessária).

### QR code e formulário de avaliação

- **QR code:** o próprio jogo gera o QR code do endereço aberto (menu inicial → *Jogar no celular*, ou tecla `Q`). Funciona sem biblioteca externa.
- **Formulário de avaliação (opcional):** no começo do script de `index.html` há um bloco de configuração:

```js
var CONFIG = { PUBLIC_URL: '', FEEDBACK_URL: '' };
```

Se você colar o link de um formulário (por exemplo, Google Forms) em `FEEDBACK_URL`, aparece o botão **Avaliar o protótipo** no menu e nas telas finais. `PUBLIC_URL` só precisa ser definido se o endereço do QR code deve ser diferente do endereço da página.

## Estrutura do repositório

```
.
├── index.html          # jogo web (HTML + CSS + JS em um único arquivo)
├── desktop/            # versão desktop em Python/pygame
│   ├── turing_please.py
│   └── requirements.txt
├── docs/
│   ├── GDD.md          # Game Design Document
│   └── img/            # capturas de tela usadas neste README
├── LICENSE
└── README.md
```

## Tecnologias

- **Web:** HTML5, CSS3 e JavaScript puro (sem frameworks e sem dependências externas). Diagramas de autômatos em SVG, áudio sintetizado com Web Audio API, QR code gerado no próprio código.
- **Desktop:** Python 3 e pygame (toda a arte desenhada com primitivas gráficas, som sintetizado, sem arquivos externos).

## Avaliação e limitações

- Protótipo **não validado empiricamente**: a contribuição para a aprendizagem ainda deve ser avaliada (quiz de verificação e formulário de avaliação estão previstos na própria aplicação).
- Os casos são **simplificações didáticas**. Em especial, a ficha 6 (busca de contraexemplo da conjectura de Goldbach, sem limite superior) usa o carimbo vermelho para "sem garantia de parada"; o que é indecidível, em geral, é o problema da parada, não aquela instância.
- Cobre apenas uma parte da disciplina (decidibilidade); conteúdos como complexidade ficaram fora do escopo.

Veja o [GDD](docs/GDD.md) para o detalhamento do design do jogo.

## Referências

Material da disciplina (pasta *Referenciais* do grupo): Castro (2015); Correia (2009); Costa e Goveia (2021); Divério e Menezes (1999); Garcia e Haeusler (2017); Menezes (2000); Oliveira e Pinto (2018); Sipser (2005); Spiner (2007); Vieira (2004).

Material da disciplina (pasta *Referenciais* do grupo):

- CASTRO, Leandro Nunes de Castro. **Fundamentos Teóricos da Computação**. São Paulo: Universidade Presbiteriana Mackenzie, 2015.
- CORREIA, António Dourado Pereira Correia. **Teoria da Computação**. Coimbra: Departamento de Engenharia Informática / FCT – Universidade de Coimbra, 2009.
- COSTA, José Félix Costa, Paula Gouveia. **Elementos de Teoria da Computação**: Folhas da disciplina de ETC. Lisboa: Universidade de Lisboa, 2021.
- DIVÉRIO, Tiarajú Asmuz Diverio, Paulo Blauth Menezes. **Teoria da computação**: Máquinas universais e computabilidade. 1. ed. Porto Alegre: Instituto de Informática da UFRGS / Editora Sagra Luzzatto, 1999.
- GARCIA, Alex de Vasconcellos Garcia, Edward Hermann Haeusler. **Linguagens formais e autômatos**. Londrina: Editora e Distribuidora Educacional S.A, 2017.
- MENEZES, Paulo Fernando Blauth Menezes. **Linguagens formais e autômatos**. 3. ed. Porto Alegre: Instituto de Informática da UFRGS / Editora Sagra Luzzatto, 2000.
- OLIVEIRA, Jayme Luiz Szwarcfiter (com programas Python por Fabiano S. Oliveira, Paulo E. D. Pinto. **Teoria computacional de grafos**: Os algoritmos. 1. ed. Rio de Janeiro: Elsevier, 2018.
- SIPSER, Michael. **Uma Introdução à Teoria da Computação**. PWS Publishing Company (orig. 1997 / trad, 2005.
- SIPSER, Michael. **Introdução à Teoria da Computação**. Trad. da 2. ed. norte-americana. São Paulo: Cengage Learning, 2007.
- VIEIRA, Newton José Vieira. **Linguagens e Máquinas**: Uma Introdução aos Fundamentos da Computação. Belo Horizonte: Departamento de Ciência da Computação / ICEx – UFMG, 2004.

Obras clássicas citadas no jogo:

- SIPSER, M. *Introduction to the Theory of Computation*. 3. ed. Cengage Learning, 2012.
- HOPCROFT, J. E.; MOTWANI, R.; ULLMAN, J. D. *Introduction to Automata Theory, Languages, and Computation*. 3. ed. Pearson, 2006.
- TURING, A. M. On Computable Numbers, with an Application to the Entscheidungsproblem. *Proceedings of the London Mathematical Society*, s2-42, n. 1, p. 230-265, 1936.
- RICE, H. G. Classes of Recursively Enumerable Sets and Their Decision Problems. *Transactions of the American Mathematical Society*, v. 74, n. 2, p. 358-366, 1953.

## Autoria

Grupo 5 (Decidibilidade) — Seminário de Teoria da Computação, UNIFAP.

Grupo 5 (Decidibilidade) — Seminário de Teoria da Computação, UNIFAP.
Integrantes: Gustavo Maciel, Vinicius Santos, Mickael Lopes, Fernando Gomes e Vitória Ataide.

## Licença

Distribuído sob a licença MIT. Veja [LICENSE](LICENSE).
