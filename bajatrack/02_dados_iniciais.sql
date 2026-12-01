-- =====================================================================
-- BajaTrack - 02_dados_iniciais.sql (DML)
-- Dados ficticios de teste. Rode DEPOIS do 01, com as tabelas vazias.
-- Subsistemas: Powertrain, Suspensao, Freio, Design e Eletronica.
-- O estoque ja esta descontado das trocas registradas em teste_peca.
-- Os ids sao gerados pelo SERIAL, na ordem dos INSERTs.
-- =====================================================================

INSERT INTO peca (codigo, nome, subsistema, quantidade_estoque, custo_unitario) VALUES
    ('PWT-001', 'Correia CVT',                  'Powertrain',  1, 320.00),  -- id 1
    ('PWT-002', 'Rolamento 6205',               'Powertrain', 13,  18.90),  -- id 2
    ('PWT-003', 'Vela de ignicao',              'Powertrain',  8,  28.50),  -- id 3
    ('GER-001', 'Tubo de aco SAE 1020',         'Design',      10, 145.00),  -- id 4
    ('GER-002', 'Parafuso M8 grau 8',           'Geral',     120,   0.80),  -- id 5
    ('DES-001', 'Cinto de seguranca 6 pontos',  'Design',      4, 210.00),  -- id 6
    ('DES-002', 'Painel de carenagem',          'Design',      3,  95.00),  -- id 7
    ('SUS-001', 'Amortecedor traseiro',         'Suspensao',   1, 780.00),  -- id 8
    ('SUS-002', 'Bucha de bandeja',             'Suspensao',  20,  12.50),  -- id 9
    ('FRE-001', 'Pastilha de freio',            'Freio',       4,  85.90),  -- id 10
    ('FRE-002', 'Disco de freio 12 pol',        'Freio',       3, 240.00),  -- id 11
    ('FRE-003', 'Fluido de freio DOT 4',        'Freio',       8,  32.00),  -- id 12
    ('ELE-001', 'Fusivel 20A',                  'Eletronica', 40,   1.50),  -- id 13
    ('ELE-002', 'Chicote eletrico principal',   'Eletronica',  2, 380.00),  -- id 14
    ('ELE-003', 'Sensor de velocidade',         'Eletronica',  5, 120.00);  -- id 15

INSERT INTO teste (data_teste, tipo_teste, piloto, duracao_min, distancia_km, observacoes) VALUES
    ('2026-03-14', 'Enduro',    'Ana Beatriz Souza', 90, 25.00, 'Teste de resistencia'),                -- id 1
    ('2026-04-02', 'Frenagem',  'Mariana Rocha',     45,  8.50, 'Pastilhas aqueceram demais'),          -- id 2
    ('2026-06-21', 'Suspensao', 'Mariana Rocha',     60, 15.00, 'Vazamento no amortecedor traseiro'),   -- id 3
    ('2026-08-15', 'Dinamico',  'Ana Beatriz Souza', 75, 20.00, NULL),                                  -- id 4
    ('2026-10-10', 'Enduro',    'Ana Beatriz Souza', 120, 32.00, 'Avaliacao de estrutura e carenagem'); -- id 5

INSERT INTO teste_peca (id_teste, id_peca, situacao, quantidade_trocada) VALUES
    (1,  4, 'OK',         0),
    (1,  5, 'Desgastada', 0),
    (1,  6, 'OK',         0),
    (1,  1, 'Desgastada', 1),
    (2, 10, 'Falhou',     2),
    (2, 11, 'Desgastada', 0),
    (2, 12, 'OK',         0),
    (3,  8, 'Falhou',     1),
    (3,  9, 'Desgastada', 0),
    (4,  2, 'OK',         0),
    (4,  3, 'OK',         0),
    (4,  7, 'OK',         0),
    (4, 14, 'OK',         0),
    (5,  7, 'Desgastada', 0),
    (5,  5, 'OK',         0),
    (5, 15, 'Desgastada', 0);
