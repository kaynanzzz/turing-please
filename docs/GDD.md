Game Design Document — Turing, Please

Versão do documento: 0.1 (protótipo) · Gênero: puzzle / simulação de inspeção documental, educacional · Plataformas: navegador (desktop e celular); versão desktop em Python/pygame · Idioma: português (Brasil)

1. Visão geral
1.1 Conceito (pitch)

Turing, Please coloca o jogador como Inspetor de Algoritmos em um guichê burocrático dos anos 80. Em cada ficha há um autômato, um trecho de código ou um problema de decisão. O jogador decide se o problema é DECIDÍVEL / PARA ou LOOP / INDECIDÍVEL e aplica o carimbo correspondente. O jogo culmina em uma ficha urgente, a Máquina D, cuja inspeção produz o paradoxo do Problema da Parada.

1.2 Problema que o jogo enfrenta

Decidibilidade é um tema abstrato, em que estudantes costumam decorar "A_TM é indecidível" sem compreender por que e sem distinguir, em casos concretos, o que tem decisor do que não tem. A proposta é treinar essa classificação em casos concretos, com retorno imediato e explicação a cada decisão.

1.3 Público-alvo

Estudantes de Ciência da Computação em Teoria da Computação / Linguagens Formais e Autômatos. Não exige experiência prévia em jogos.

1.4 Objetivos de aprendizagem

Ao final do turno, o jogador deve ser capaz de:

#	Objetivo	Nível (Bloom)
O1	Reconhecer que DFAs sempre param e que A_DFA e E_DFA são decidíveis	Compreender
O2	Identificar laços com limite constante (param) e laços sem garantia de parada	Analisar
O3	Relacionar A_CFG à existência de decisor (CYK / forma normal de Chomsky)	Compreender
O4	Classificar EQ_TM como indecidível e justificar por redução	Analisar
O5	Reproduzir o argumento de diagonalização do Problema da Parada	Aplicar / Explicar
2. Mecânicas e regras
2.1 Laço principal (core loop)
Chega uma ficha (animação de deslize).
O jogador lê a ficha e, se quiser, consulta o Manual ou pede uma dica.
Decide e aplica o carimbo (verde ou vermelho).
Recebe o relatório: acerto/erro, veredito correto e explicação teórica.
Próxima ficha, até a ficha 8.
2.2 Regras do turno clássico
Elemento	Regra
Fichas	8, em dificuldade crescente
Tempo	10 minutos para o turno (não corre durante o relatório)
Acerto	+100 créditos
Combo	A partir do 2º acerto seguido, bônus de +25 × (combo − 1), máximo +100
Erro	−50 créditos, +1 infração, combo zerado
Demissão	3 infrações ou fim do tempo
Dica	Custa −20 créditos (uma vez por ficha)
Ficha 8	Não pontua: qualquer carimbo gera o paradoxo e leva à tela final
2.3 Modo apresentação (uso em sala)

Criado para o seminário. Sem timer e sem demissão.

Votação da plateia: contagem de votos em PARA/LOOP (teclas A/D ou toque), com cronômetro de 10 s. Quando a maioria acerta, a plateia ganha 1 ponto.
Navegação entre fichas sem carimbar (PgUp/PgDn).
Sequência curta (fichas 1, 4, 6, 7, 8) ou completa (8 fichas).
QR code do endereço publicado, para que a turma jogue no celular.
3. Conteúdo: as 8 fichas
Ficha	Ref.	Conteúdo	Veredito	Conceito
1	A_DFA	DFA de 3 estados; "aceita 101?"	PARA	Todo DFA para em |w| passos
2	LOOP-01	x = 1; enquanto x > 0: x = x + 1	LOOP	Condição nunca se torna falsa
3	E_DFA	DFA com estado final inalcançável	PARA	Busca em grafo é finita
4	LOOP-02	para i de 1 ate 1000 com pare em 999	PARA	Limite constante garante o fim
5	A_CFG	S -> aSb | ab, cadeia aabb	PARA	CYK / Chomsky
6	LOOP-03	Busca de contraexemplo sem limite	LOOP	Semidecidibilidade, sem garantia de parada
7	EQ_TM	Equivalência de duas TMs	INDECIDÍVEL	Redução de A_TM; Teorema de Rice
8	A_TM / HALT	Máquina D sobre <D>	PARADOXO	Diagonalização

Nota de rigor: a ficha 6 é uma simplificação didática. O programa só para se a conjectura de Goldbach for falsa (problema em aberto), logo "não há garantia de parada". Em teoria, o que é indecidível é o problema geral da parada, não esta instância. A seção Dúvidas frequentes do jogo explica isso.

3.1 Narrativa

Ambientação satírica de repartição ("Glória ao algoritmo que sempre para"). A progressão leva do trivial (DFA) ao impossível (Máquina D). A ficha 8 é marcada como urgente e quebra a lógica do jogo: nenhum carimbo está correto.

4. Elementos de gamificação (MDA)
Camada	Elementos
Mecânicas	Carimbar, pontuação, combo, infrações, tempo, dicas, votação da plateia
Dinâmicas	Consultar o manual × arriscar; pressão de tempo; aprendizado por tentativa e explicação; competição coletiva (plateia)
Estéticas	Desafio, descoberta (o paradoxo), narrativa/fantasia (burocracia dos anos 80), sensação sensorial (carimbo, som, confete, glitch)

Feedback imediato: cada carimbo recebe relatório com explicação. Progressão: dificuldade crescente e classificação final (de "Candidato a Oráculo" a "Inspetor Turing-Completo").

5. Conteúdo de apoio ao aprendizado
Manual do Inspetor: 4 abas (DFAs, Loops, CFGs, Turing), sempre à mão durante o jogo.
Seção Conhecimento: Conhecimento Prévio e Conhecimento do Tema em 4 níveis (básico → avançado), com exemplos, simulador de DFA, mapa ficha↔teoria, dúvidas frequentes e referências.
Quiz de verificação: 6 questões de múltipla escolha com explicação (opções embaralhadas).
Telas finais: prova do Problema da Parada, resumo educativo e ficha de desempenho.
6. Interface e controles
Desktop: três áreas — Manual (esquerda), mesa de inspeção com a ficha (centro) e carimbos/painéis (direita). HUD no topo (turno, ficha, tempo, créditos, infrações ou pontos da plateia).
Celular: coluna única; carimbos fixos na parte inferior; Manual como painel sobreposto.
Entrada: teclado, mouse e toque (ver tabela de controles no README).
Acessibilidade (limitada neste protótipo): botões reais com foco; texto ajustável pelo zoom do navegador. Ainda não há modo de alto contraste nem leitor de tela revisado.
7. Arte e áudio
Estética: retrô anos 80 — papel sépia, mesa de feltro, CRT em verde fósforo e carimbos em vermelho/verde. Tudo desenhado por código (SVG/CSS na web; pygame.draw no desktop), sem arquivos de imagem ou som externos.
Áudio: sintetizado em tempo de execução (Web Audio API / pygame mixer): clique, papel, carimbo, acerto, erro, alarme, glitch, fanfarra. Pode ser silenciado (M).
Efeitos: deslize da ficha, tremor de tela, confete, e sequência de glitch (separação de cores, ruído, faixa de alerta) no paradoxo.
8. Arquitetura técnica
Item	Web (principal)	Desktop
Linguagem	HTML5 + CSS3 + JavaScript puro	Python 3 + pygame
Dependências	Nenhuma	pygame
Entrega	index.html único, hospedável em GitHub Pages / Vercel	turing_please.py
Estado	Objeto G em memória, sem armazenamento persistente	Classe Game
Dados do jogo	Vetor CASES (fichas), MANUAL_TABS, KNOW, QUIZ	Vetor CASES, MANUAL_TABS
QR code	Gerador próprio (byte mode, correção M, versões 1 a 10)	—

Adicionar uma ficha nova é incluir um objeto em CASES (id, tipo, conteúdo, pergunta, resposta, dica e explicação).

Verificação realizada: simulação automatizada em navegador (computador e celular) dos dois modos, do paradoxo, da demissão e do Conhecimento, sem erros de console. O gerador de QR code foi validado decodificando as imagens geradas (versões 1 a 10).

9. Plano de avaliação (apoio ao DSR)

Este jogo é o artefato do ciclo de Design Science Research do grupo. Itens abaixo são o plano; não há resultados ainda.

Pergunta	Instrumento	Quando
O jogo é compreensível e utilizável?	Formulário de avaliação (botão Avaliar o protótipo, via CONFIG.FEEDBACK_URL)	Após a apresentação
A turma consegue classificar os casos?	Votação da plateia no modo apresentação (acertos da maioria por ficha)	Durante a apresentação
Há ganho de compreensão?	Quiz de 6 questões (pré/pós, se o grupo optar por aplicar duas vezes)	Antes e depois do jogo

Ameaças à validade (já conhecidas): amostra pequena e não aleatória (colegas da turma); ausência de grupo de controle; o quiz mede a recordação imediata, não a retenção; o autor do artefato também conduz a avaliação.

10. Riscos e limitações
Cobertura restrita a decidibilidade; não trata complexidade (P × NP).
Alguns casos são simplificações didáticas (ver ficha 6).
Jogo curto: 8 fichas, sem aleatoriedade; pouca rejogabilidade além do modo apresentação e do quiz.
Acessibilidade ainda básica.
11. Evolução prevista (roadmap)
Mais fichas por tema (EQ_DFA, E_CFG, REGULAR_TM, problemas de redução guiada).
Ordem e sorteio de fichas por nível de dificuldade.
Modo de alto contraste e revisão de acessibilidade.
Registro local do melhor desempenho.
Validação com grupo maior e instrumento de aprendizagem pré/pós.
12. Referências

Material da disciplina:

CASTRO, Leandro Nunes de. Fundamentos teóricos da computação. São Paulo: Universidade Presbiteriana Mackenzie, 2015. Material didático.
CORREIA, António Dourado Pereira. Teoria da computação. Coimbra: Departamento de Engenharia Informática, Faculdade de Ciências e Tecnologia, Universidade de Coimbra, 2009. Texto de apoio.
COSTA, José Félix; GOUVEIA, Paula. Elementos de teoria da computação. Lisboa: Universidade de Lisboa, 2021. Folhas da disciplina.
DIVERIO, Tiarajú Asmuz; MENEZES, Paulo Blauth. Teoria da computação: máquinas universais e computabilidade. Porto Alegre: Instituto de Informática da UFRGS: Sagra Luzzatto, 1999. (Série Livros Didáticos, n. 5).
GARCIA, Alex de Vasconcellos; HAEUSLER, Edward Hermann. Linguagens formais e autômatos. Londrina: Editora e Distribuidora Educacional, 2017.
MENEZES, Paulo Blauth. Linguagens formais e autômatos. 3. ed. Porto Alegre: Instituto de Informática da UFRGS: Sagra Luzzatto, 2000. (Série Livros Didáticos, n. 3).
SIPSER, Michael. Uma introdução à teoria da computação. Versão parcial de 11 fev. 2005. Tradução de Ruy J. G. B. de Queiroz. Original: Introduction to the Theory of Computation. PWS, 1997.
SIPSER, Michael. Introdução à teoria da computação. Tradução da 2. ed. norte-americana. São Paulo: Cengage Learning, 2007.
SZWARCFITER, Jayme Luiz. Teoria computacional de grafos: os algoritmos. Com programas em Python de Fabiano S. Oliveira e Paulo E. D. Pinto. 1. ed. Rio de Janeiro: Elsevier, 2018.
VIEIRA, Newton José. Linguagens e máquinas: uma introdução aos fundamentos da computação. Belo Horizonte: Departamento de Ciência da Computação, Universidade Federal de Minas Gerais, 2004.
SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012.
HOPCROFT, J. E.; MOTWANI, R.; ULLMAN, J. D. Introduction to Automata Theory, Languages, and Computation. 3. ed. Pearson, 2006.
TURING, A. M. On Computable Numbers, with an Application to the Entscheidungsproblem. Proc. London Math. Soc., s2-42, p. 230-265, 1936.
RICE, H. G. Classes of Recursively Enumerable Sets and Their Decision Problems. Trans. Amer. Math. Soc., v. 74, p. 358-366, 1953.
Jogo inspirado, na mecânica geral, em Papers, Please (Lucas Pope, 2013). Nenhum recurso do jogo original é utilizado.
