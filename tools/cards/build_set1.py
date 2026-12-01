"""Coleção 1 · Porto Âmbar (150 cartas). Gera data/cards/porto_ambar.json.

Ser: (id, nome, raridade, custo, força, [palavras-chave], arquétipo, visual)
Força de referência sem habilidade: custo 0→2, 1→3, 2→5, 3→6, 4→8, 5→9, 6→11, 7→12.
Cada palavra-chave "custa" força, então cartas com habilidade forte têm número menor.
Palavras-chave: "nome" ou "nome:param" ou "nome:p1:p2" (ver docs/DESIGN.md, seção 4)."""
import json, sys, collections

S = {}
S['hum'] = [
    ('doran', 'Capitão Doran', 'R', 4, 6, ['guardiao:hum', 'escudo'], 'guarda', 'capitão veterano com escudo de brasa, pôr do sol no porto'),
    ('lina', 'Lina, Aprendiz', 'C', 1, 2, ['eco'], 'mercadores', 'jovem aprendiz erguendo uma carta brilhante na rua ao anoitecer'),
    ('sora', 'Diplomata Sora', 'I', 2, 3, ['escudo', 'tregua'], 'guarda', 'diplomata serena de manto branco com pergaminho selado'),
    ('kade', 'Mercenário Kade', 'C', 3, 6, [], 'capitaes', 'mercenário com lâmina de energia num beco de neon'),
    ('recruta_hum', 'Recruta Humano', 'C', 2, 5, [], 'capitaes', 'recruta nervoso com lanterna no cais nebuloso'),
    ('guarda_porto', 'Guarda do Porto', 'C', 2, 4, ['camuflagem:pyr'], 'guarda', 'guarda com lança e capa de chuva no farol'),
    ('sentinela', 'Sentinela da Muralha', 'C', 3, 5, ['escudo'], 'guarda', 'sentinela no alto da muralha de pedra, tochas'),
    ('cambista', 'Cambista do Mercado', 'C', 1, 2, ['saque:1'], 'mercadores', 'cambista sorridente contando moedas de âmbar'),
    ('marinheira', 'Marinheira Veterana', 'C', 2, 4, ['iniciativa:1'], 'capitaes', 'marinheira puxando cordas no convés sob tempestade'),
    ('cartografo', 'Cartógrafo', 'C', 1, 1, ['visao'], 'mercadores', 'cartógrafo com mapas estelares e lupa'),
    ('contrabandista', 'Contrabandista', 'C', 2, 3, ['saque:1', 'eco'], 'mercadores', 'contrabandista escondendo caixas no cais à noite'),
    ('arqueira', 'Arqueira das Docas', 'I', 3, 5, ['iniciativa:2'], 'capitaes', 'arqueira mirando do topo de um mastro'),
    ('escudeiro', 'Escudeiro Leal', 'I', 2, 3, ['guardiao:hum'], 'guarda', 'escudeiro ajoelhado com escudo enorme'),
    ('banqueira', 'Banqueira de Âmbar', 'I', 3, 4, ['fortuna', 'saque:1'], 'mercadores', 'banqueira elegante num cofre cheio de âmbar'),
    ('almirante', 'Almirante Voss', 'I', 5, 8, ['iniciativa:2'], 'capitaes', 'almirante na proa do navio, vento e espuma'),
    ('inventora', 'Inventora Yara', 'I', 3, 4, ['despertar:2:4'], 'mercadores', 'inventora com braço mecânico e engrenagens'),
    ('juiz', 'Juiz do Vórtice', 'R', 4, 5, ['silencio'], 'guarda', 'juiz de torneio com toga e balança de cristal'),
    ('mara', 'Mara, a Anfitriã', 'R', 3, 4, ['fortuna', 'visao'], 'mercadores', 'dona da cantina servindo bebidas brilhantes'),
    ('yuna', 'Yuna Hart', 'R', 5, 7, ['iniciativa:3', 'saque:1'], 'capitaes', 'campeã humana com casaco longo e cartas voando'),
    ('aurelion', 'Aurelion Voss', 'L', 7, 9, ['iniciativa:3', 'roubo'], 'capitaes', 'primeiro campeão humano, armadura dourada, coroa de luz'),
]
S['vae'] = [
    ('oraculo', 'Oráculo de Prisma', 'R', 6, 10, ['visao'], 'visao', 'oráculo de cristal com auréola e esfera de luz'),
    ('sirena', 'Sirena Vael', 'I', 3, 2, ['espelho'], 'espelhos', 'dançarina de cristal com fitas de seda rosa'),
    ('arquiteto', 'Arquiteto de Luz', 'R', 3, 3, ['bencao:vae:2'], 'prisma', 'engenheiro de cristal erguendo torre de luz'),
    ('eco_cristal', 'Eco Cristalino', 'C', 1, 1, ['eclipse'], 'espelhos', 'criaturinha de cristal abraçando gema na caverna'),
    ('recruta_vae', 'Recruta Vael', 'C', 2, 5, [], 'prisma', 'soldado de cristal com escudo sob auroras'),
    ('aprendiz_luz', 'Aprendiz de Luz', 'C', 1, 3, [], 'prisma', 'estudante de cristal com livro flutuante'),
    ('lapidador', 'Lapidador', 'C', 2, 4, ['vinculo:vae:1'], 'prisma', 'artesão lapidando um cristal gigante'),
    ('reflexo', 'Reflexo', 'C', 2, 2, ['espelho'], 'espelhos', 'figura feita de espelhos quebrados'),
    ('vigia_torre', 'Vigia da Torre', 'C', 2, 3, ['visao'], 'visao', 'vigia de cristal no alto da torre de luz'),
    ('prismatico', 'Guerreiro Prismático', 'C', 3, 6, [], 'prisma', 'guerreiro de cristal multicolorido em pose de luta'),
    ('cantora', 'Cantora de Cristal', 'C', 1, 2, ['emboscada:2'], 'espelhos', 'cantora de cristal cuja voz vira notas de luz'),
    ('estilhaco', 'Estilhaço', 'I', 2, 3, ['contracaca'], 'espelhos', 'criatura feita de lascas afiadas'),
    ('guardiao_luz', 'Guardião de Luz', 'I', 4, 6, ['camuflagem:hum'], 'prisma', 'guardião alto com lança de luz'),
    ('mestra_espelhos', 'Mestra dos Espelhos', 'I', 4, 3, ['espelho', 'eco'], 'espelhos', 'feiticeira rodeada de espelhos flutuantes'),
    ('astronomo', 'Astrônomo Vael', 'I', 3, 4, ['vigia'], 'visao', 'astrônomo olhando o céu num telescópio de cristal'),
    ('farol', 'Farol Vivo', 'I', 5, 8, ['aura:1'], 'prisma', 'gigante de cristal com luz pulsando no peito'),
    ('seraphel', 'Seraphel, a Primeira', 'L', 6, 8, ['espelho', 'furtiva'], 'espelhos', 'primeira campeã mundial, asas de cristal'),
    ('quill', 'Oráculo Quill', 'R', 5, 7, ['visao', 'vigia'], 'visao', 'guardião de Cristália com pena de luz'),
    ('selene', 'Selene Varr', 'R', 6, 9, ['eclipse', 'furtiva'], 'visao', 'campeã mundial, cristal escuro e véu estrelado'),
    ('catedral', 'Colosso da Catedral', 'R', 7, 13, [], 'prisma', 'colosso de cristal do tamanho de uma catedral'),
]
S['oss'] = [
    ('kherra', 'Rainha Kherra', 'L', 7, 10, ['enxame:2', 'bencao:oss:1'], 'enxame', 'rainha da colmeia no trono dourado'),
    ('tok', 'Operária Tok', 'C', 1, 2, ['bencao:oss:1'], 'enxame', 'operária erguendo uma gema na mina'),
    ('kzik', "Soldado Kz'ik", 'C', 3, 6, [], 'enxame', 'guerreiro de quitina escura com lâmina curva'),
    ('escavadora', 'Escavadora', 'I', 2, 2, ['derrubar'], 'mineradores', 'escavadora com óculos rompendo a parede do túnel'),
    ('recruta_oss', 'Recruta Ossari', 'C', 2, 5, [], 'enxame', 'jovem soldado correndo nos trilhos da mina'),
    ('larva', 'Larva Dourada', 'C', 0, 1, ['enxame:1'], 'enxame', 'larvinha dourada brilhante num favo'),
    ('zangao', 'Zangão', 'C', 1, 2, ['enxame:1'], 'enxame', 'zangão com asas zumbindo'),
    ('mineira', 'Mineira de Âmbar', 'C', 2, 3, ['despertar:1:3'], 'mineradores', 'mineira com picareta e lanterna'),
    ('obreira', 'Obreira Fiel', 'C', 1, 1, ['sacrificio:3'], 'sacrificio', 'operária carregando um favo nas costas'),
    ('guarda_favo', 'Guarda do Favo', 'C', 3, 5, ['vinculo:oss:1'], 'enxame', 'guarda com escudo hexagonal'),
    ('tunelador', 'Tunelador', 'C', 2, 4, ['camuflagem:hum'], 'mineradores', 'cavador emergindo do chão'),
    ('cuidadora', 'Cuidadora da Ninhada', 'I', 2, 2, ['saque:1', 'enxame:1'], 'enxame', 'cuidadora entre ovos luminosos'),
    ('mártir', 'Mártir da Colmeia', 'I', 3, 3, ['sacrificio:4'], 'sacrificio', 'guerreira envolta em luz âmbar'),
    ('engenheira', 'Tok-Ra, Engenheira', 'I', 3, 3, ['tempo'], 'mineradores', 'engenheira com óculos e ferramentas'),
    ('broca', 'Broca Viva', 'I', 4, 6, ['derrubar'], 'mineradores', 'máquina-inseto com broca na cabeça'),
    ('enxame_vivo', 'Enxame Vivo', 'I', 4, 5, ['enxame:2'], 'enxame', 'nuvem de mil insetinhos dourados'),
    ('general', 'General Thrax', 'R', 5, 7, ['enxame:2', 'escudo'], 'enxame', 'general de quatro braços com armadura'),
    ('sacerdotisa', 'Sacerdotisa do Âmbar', 'R', 4, 4, ['sacrificio:5', 'eco'], 'sacrificio', 'sacerdotisa com incenso dourado'),
    ('ancia', 'Anciã da Mina', 'R', 3, 3, ['tempo', 'saque:1'], 'mineradores', 'anciã com cristais nos ombros'),
    ('colosso_oss', 'Colosso de Quitina', 'C', 6, 10, ['enxame:1'], 'enxame', 'besouro colossal blindado'),
]
S['mur'] = [
    ('bruxa', 'Bruxa do Brejo', 'I', 3, 3, ['veneno:3'], 'veneno', 'bruxa-sapo encapuzada com orbe venenoso'),
    ('gulo', 'Gulo, o Mercador', 'I', 2, 2, ['saque:1', 'roubo'], 'ladroes', 'sapo de cartola mostrando uma gema'),
    ('trapaceiro', 'Sapo Trapaceiro', 'C', 1, 2, ['eco'], 'ecos', 'sapo saltando com uma carta entre os dedos'),
    ('barao', 'Barão do Lodo', 'R', 5, 6, ['bencao:mur:2', 'veneno:2'], 'veneno', 'barão-sapo gordo no trono de raízes'),
    ('recruta_mur', 'Recruta Murk', 'C', 2, 5, [], 'veneno', 'soldado-sapo com escudo na chuva'),
    ('girino', 'Girino Ladino', 'C', 0, 1, ['eco'], 'ecos', 'girino travesso com máscara'),
    ('herbalista', 'Herbalista', 'C', 1, 1, ['veneno:2'], 'veneno', 'sapa colhendo cogumelos luminosos'),
    ('batedor', 'Batedor de Bolsos', 'C', 2, 3, ['roubo'], 'ladroes', 'sapo rápido roubando uma bolsa'),
    ('coaxador', 'Coaxador do Pântano', 'C', 2, 4, ['aura:1'], 'veneno', 'sapo enorme coaxando ondas verdes'),
    ('lodo_vivo', 'Lodo Vivo', 'C', 2, 3, ['renascer'], 'ecos', 'massa de lodo com olhos'),
    ('pescador', 'Pescador Murk', 'C', 3, 6, [], 'ladroes', 'sapo pescador com vara e lanterna'),
    ('feiticeira', 'Feiticeira do Lodo', 'I', 3, 2, ['veneno:3', 'aura:1'], 'veneno', 'feiticeira com caldeirão borbulhante'),
    ('receptador', 'Receptador', 'I', 3, 3, ['saque:2'], 'ladroes', 'sapo atrás de um balcão de objetos roubados'),
    ('espectro', 'Espectro do Brejo', 'I', 2, 2, ['eco', 'renascer'], 'ecos', 'sapo fantasma na névoa'),
    ('cobradora', 'Cobradora', 'I', 4, 5, ['roubo', 'escudo'], 'ladroes', 'sapa de óculos com livro de dívidas'),
    ('rainha_lirios', 'Rainha dos Lírios', 'I', 4, 6, ['camuflagem:pyr'], 'ecos', 'rainha-sapo sobre um lírio gigante'),
    ('mirra', 'Mirra Tide', 'R', 5, 6, ['roubo', 'saque:1'], 'ladroes', 'jogadora profissional com chapéu de abas largas'),
    ('grux', 'Grux, o Primeiro Mercador', 'L', 6, 7, ['roubo', 'fortuna'], 'ladroes', 'velho sapo dourado sobre pilha de tesouros'),
    ('pantanoso', 'Gigante Pantanoso', 'C', 5, 9, [], 'veneno', 'sapo gigante coberto de musgo'),
    ('alquimista', 'Alquimista Verde', 'R', 3, 3, ['veneno:2', 'eco'], 'veneno', 'alquimista com frascos fumegantes'),
]
S['pyr'] = [
    ('ignar', 'Ignar, o Forjador', 'R', 5, 7, ['bencao:pyr:2', 'despertar:2:3'], 'forja', 'ferreiro de obsidiana martelando lâmina'),
    ('brasa', 'Brasa Apagada', 'C', 0, 1, ['eclipse'], 'furia', 'brasa pequena com lanterna nas cinzas'),
    ('duelista', 'Duelista de Magma', 'I', 3, 5, ['predador'], 'demolicao', 'esgrimista de rocha saltando sobre lava'),
    ('vulcanica', 'Vulcânica', 'I', 3, 3, ['veneno:3'], 'demolicao', 'feiticeira vulcânica arremessando orbe'),
    ('recruta_pyr', 'Recruta Pyrr', 'C', 2, 5, [], 'forja', 'soldado de rocha com escudo entre colunas de basalto'),
    ('fagulha', 'Fagulha', 'C', 0, 2, [], 'furia', 'faísca viva saltitante'),
    ('carvoeiro', 'Carvoeiro', 'C', 1, 2, ['furia:2'], 'furia', 'trabalhador de rocha com pá de carvão'),
    ('martelo', 'Martelo de Basalto', 'C', 3, 5, ['derrubar'], 'demolicao', 'guerreiro com martelo gigante'),
    ('aprendiz_forja', 'Aprendiz da Forja', 'C', 2, 3, ['despertar:2:4'], 'forja', 'aprendiz soprando fole na forja'),
    ('lava_viva', 'Lava Viva', 'C', 2, 4, ['furia:1'], 'furia', 'serpente de lava'),
    ('golem', 'Golem de Obsidiana', 'C', 4, 8, [], 'forja', 'golem de obsidiana com rachaduras de fogo'),
    ('incendiaria', 'Incendiária', 'I', 3, 3, ['furia:3'], 'furia', 'jovem pyrr com cabelo de fogo selvagem'),
    ('demolidor', 'Demolidor', 'I', 4, 5, ['derrubar', 'predador'], 'demolicao', 'brutamontes derrubando uma torre'),
    ('fornalha', 'Fornalha Ambulante', 'I', 5, 6, ['tributo:5'], 'forja', 'fornalha com pernas'),
    ('kaelos', 'Kaelos', 'R', 5, 7, ['furia:3', 'predador'], 'furia', 'n.º 2 do mundo, chamas azuis'),
    ('fenix', 'Fênix de Cinzas', 'R', 4, 5, ['renascer', 'furia:2'], 'furia', 'ave de fogo renascendo das cinzas'),
    ('titan', 'Titã da Caldeira', 'R', 7, 12, ['derrubar'], 'demolicao', 'titã emergindo do vulcão'),
    ('ignis', 'Ignis', 'I', 4, 6, ['furia:2'], 'furia', 'duelista orgulhoso com capa vermelha'),
    ('ferreira', 'Ferreira de Runas', 'C', 3, 4, ['bencao:pyr:1'], 'forja', 'ferreira gravando runas incandescentes'),
    ('magmor', 'Magmor, o Indomável', 'L', 7, 11, ['furia:3', 'derrubar'], 'demolicao', 'dragão de magma'),
]
S['nhu'] = [
    ('medusa', 'Medusa do Vazio', 'C', 1, 1, ['eclipse'], 'eclipse', 'água-viva violeta diante de um eclipse'),
    ('vidente', 'Vidente Nhul', 'R', 3, 3, ['vigia'], 'ilusao', 'vidente com orbe que mostra uma carta'),
    ('sonhador', 'Sonhador', 'I', 2, 1, ['espelho'], 'ilusao', 'nhul dormindo entre bolhas de sonho'),
    ('leviata', 'Leviatã Nhul', 'L', 7, 11, ['silencio', 'furtiva'], 'silencio', 'leviatã colossal coroado no abismo'),
    ('recruta_nhu', 'Recruta Nhul', 'C', 2, 5, [], 'silencio', 'pequeno soldado nhul com lanterna'),
    ('bolha', 'Bolha Errante', 'C', 0, 0, ['eclipse', 'eco'], 'eclipse', 'bolha com um olho curioso'),
    ('sombra', 'Sombra Viva', 'C', 1, 2, ['disfarce'], 'ilusao', 'sombra sem forma com dois olhos'),
    ('mensageira', 'Mensageira Estelar', 'C', 2, 3, ['visao'], 'ilusao', 'nhul carregando cartas estelares'),
    ('tentaculo', 'Tentáculo do Abismo', 'C', 2, 4, ['camuflagem:mur'], 'silencio', 'tentáculo saindo de um portal'),
    ('eclipse_menor', 'Arauto do Eclipse', 'C', 2, 2, ['eclipse', 'escudo'], 'eclipse', 'arauto com sino escuro'),
    ('silente', 'Monge Silente', 'C', 3, 4, ['silencio'], 'silencio', 'monge nhul de olhos fechados'),
    ('nebulosa', 'Nebulosa', 'C', 3, 6, [], 'silencio', 'nuvem estelar com rosto'),
    ('ilusionista', 'Ilusionista', 'I', 3, 3, ['disfarce', 'emboscada:2'], 'ilusao', 'ilusionista com cartola de estrelas'),
    ('devoradora', 'Devoradora de Luz', 'I', 3, 2, ['eclipse', 'veneno:2'], 'eclipse', 'criatura que suga luz das estrelas'),
    ('velamina', 'Velâmina', 'R', 4, 4, ['disfarce', 'visao'], 'ilusao', 'barwoman vidente com coroa de névoa'),
    ('nyxthal', "Nyx'thal", 'R', 5, 6, ['silencio', 'aura:1'], 'silencio', 'antigo campeão envolto em silêncio'),
    ('portal', 'Guardiã do Portal', 'I', 4, 5, ['furtiva'], 'silencio', 'guardiã diante de um portal violeta'),
    ('estrela_morta', 'Estrela Morta', 'I', 4, 2, ['eclipse', 'saque:1'], 'eclipse', 'estrela apagada com anel'),
    ('ordem', 'Agente da Ordem', 'R', 3, 3, ['disfarce', 'roubo'], 'ilusao', 'agente encapuzado com o símbolo do eclipse'),
    ('abissal', 'Abissal', 'C', 5, 9, [], 'silencio', 'criatura gigante do vazio'),
]

# Táticas are traps: set face down after your Being, they stay until you choose to activate them,
# which you can do only when their condition ("quando") happens on the table.
QUANDO = {
    'cacada': 'Se sua carta for caçada',
    'perdendo': 'Se sua carta estiver perdendo',
    'vencendo': 'Se sua carta estiver vencendo',
    'empate': 'Se você empatar',
    'reliquia': 'Se um rival tiver Relíquia',
    'ultimo': 'Se você jogou por último',
    'palavras': 'Se um rival tiver habilidade',
    'oposta': 'Se a espécie oposta estiver na mesa',
}
TATICAS = [
    ('t_rede', 'Rede de Trégua', 'C', 1, ['tregua'], 'cacada', 'ninguém caça nesta rodada.'),
    ('t_refugio', 'Refúgio', 'C', 2, ['protege'], 'cacada', 'ela fica na rodada.'),
    ('t_reforco', 'Reforço', 'C', 2, ['forca:3'], 'perdendo', 'ela ganha +3.'),
    ('t_cilada', 'Cilada', 'C', 2, ['veneno:4'], 'perdendo', 'o maior rival perde 4.'),
    ('t_retirada', 'Retirada', 'C', 1, ['eco'], 'perdendo', 'se perder, volta pra sua mão.'),
    ('t_contra', 'Contra-ataque', 'I', 2, ['contracaca'], 'cacada', 'a caçadora sai junto.'),
    ('t_eclipse', 'Noite Súbita', 'I', 2, ['eclipse'], 'perdendo', 'o menor número vence.'),
    ('t_furto', 'Bolso Furado', 'C', 1, ['saque:2'], 'vencendo', 'compre 2 cartas.'),
    ('t_tempestade', 'Tempestade de Cristal', 'R', 3, ['anula_reliquias'], 'reliquia', 'Relíquias não funcionam nesta rodada.'),
    ('t_espelho', 'Truque de Espelho', 'I', 3, ['espelho'], 'perdendo', 'ela copia o maior número.'),
    ('t_emboscada', 'Emboscada', 'C', 1, ['emboscada:4'], 'ultimo', 'sua carta ganha +4.'),
    ('t_barreira', 'Barreira', 'I', 2, ['furtiva'], 'cacada', 'ela não pode ser caçada.'),
    ('t_nevoa', 'Névoa Tóxica', 'I', 2, ['aura:2'], 'perdendo', 'todos os rivais perdem 2.'),
    ('t_dobro', 'Aposta Dobrada', 'R', 3, ['ponto_extra'], 'vencendo', 'ganhe 1 ponto extra.'),
    ('t_maldicao', 'Maldição do Silêncio', 'R', 3, ['silencio'], 'palavras', 'anula as habilidades dos rivais.'),
    ('t_empate', 'Mão do Vórtice', 'C', 1, ['escudo'], 'empate', 'você vence o empate.'),
    ('t_sabotagem', 'Sabotagem', 'I', 2, ['derrubar'], 'reliquia', 'se vencer, vira 1 Relíquia rival pra baixo.'),
    ('t_presa', 'Instinto de Presa', 'I', 2, ['predador'], 'oposta', 'sua carta caça a espécie oposta.'),
]
ARTEFATOS = [
    ('a_muralha', 'Muralha de Porto Âmbar', 'R', 3, ['guardiao:hum'], 'Seus Humanos não podem ser caçados.'),
    ('a_prisma', 'Prisma Eterno', 'I', 2, ['bencao:vae:2'], 'Seus Vael +2.'),
    ('a_favo', 'Favo Real', 'I', 2, ['bencao:oss:2'], 'Seus Ossari +2.'),
    ('a_caldeirao', 'Caldeirão do Lodo', 'I', 2, ['bencao:mur:2'], 'Seus Murk +2.'),
    ('a_bigorna', 'Bigorna de Ignar', 'I', 2, ['bencao:pyr:2'], 'Seus Pyrr +2.'),
    ('a_lente', 'Lente do Vazio', 'R', 3, ['vigia'], 'Você sempre joga por último.'),
    ('a_ampulheta', 'Ampulheta de Âmbar', 'R', 3, ['tempo'], '+1 cristal por rodada.'),
    ('a_amuleto', 'Amuleto da Fortuna', 'I', 2, ['fortuna'], 'Quando vencer, compre 1.'),
]
LOCAIS = [
    ('l_cais', 'Cais de Porto Âmbar', 'C', 1, ['local_saque'], 'O vencedor de cada rodada compra 1.'),
    ('l_pantano', 'Pântano Venenoso', 'I', 2, ['local_veneno'], 'Todo Veneno tira 2 a mais.'),
    ('l_vulcao', 'Boca do Vulcão', 'I', 2, ['local_forca'], 'Cartas de custo 4 ou mais ganham +2.'),
    ('l_vazio', 'Noite Eterna', 'R', 3, ['eclipse'], 'Enquanto estiver ativo, o menor número vence.'),
]

def main(out):
    cards = []
    for sp, lst in S.items():
        for (cid, n, r, c, f, kw, arch, vis) in lst:
            cards.append({'id': cid, 't': 'ser', 's': sp, 'n': n, 'r': r, 'c': c, 'f': f, 'kw': kw, 'arq': arch, 'arte': vis, 'col': 1})
    for (cid, n, r, c, kw, q, txt) in TATICAS:
        cards.append({'id': cid, 't': 'tatica', 's': '', 'n': n, 'r': r, 'c': c, 'f': 0, 'kw': kw, 'quando': q,
                      'txt': QUANDO[q] + ': ' + txt, 'col': 1})
    for (cid, n, r, c, kw, txt) in ARTEFATOS:
        cards.append({'id': cid, 't': 'artefato', 's': '', 'n': n, 'r': r, 'c': c, 'f': 0, 'kw': kw, 'txt': txt, 'col': 1})
    for (cid, n, r, c, kw, txt) in LOCAIS:
        cards.append({'id': cid, 't': 'local', 's': '', 'n': n, 'r': r, 'c': c, 'f': 0, 'kw': kw, 'txt': txt, 'col': 1})
    ids = [c['id'] for c in cards]
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    assert not dup, dup
    json.dump(cards, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('cartas:', len(cards), collections.Counter(c['t'] for c in cards))
    print('raridade:', collections.Counter(c['r'] for c in cards))
    print('curva (Seres):', sorted(collections.Counter(c['c'] for c in cards if c['t'] == 'ser').items()))
    print('arquétipos:', len(set(c.get('arq') for c in cards if c['t'] == 'ser')))

main(sys.argv[1])
