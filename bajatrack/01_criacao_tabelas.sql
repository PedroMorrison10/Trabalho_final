-- =====================================================================
-- BajaTrack - 01_criacao_tabelas.sql (DDL)
-- Cria as 3 tabelas, chaves e restricoes de integridade.
-- Pode ser executado de novo: apaga as tabelas antes de criar.
-- =====================================================================

DROP TABLE IF EXISTS teste_peca CASCADE;
DROP TABLE IF EXISTS teste      CASCADE;
DROP TABLE IF EXISTS peca       CASCADE;

CREATE TABLE peca (
    id_peca            SERIAL        PRIMARY KEY,
    codigo             VARCHAR(30)   NOT NULL UNIQUE,
    nome               VARCHAR(100)  NOT NULL,
    subsistema         VARCHAR(40)   NOT NULL,
    quantidade_estoque INT           NOT NULL DEFAULT 0 CHECK (quantidade_estoque >= 0),
    custo_unitario     NUMERIC(10,2) NOT NULL CHECK (custo_unitario >= 0)
);

CREATE TABLE teste (
    id_teste     SERIAL       PRIMARY KEY,
    data_teste   DATE         NOT NULL,
    tipo_teste   VARCHAR(30)  NOT NULL
                 CHECK (tipo_teste IN ('Enduro', 'Aceleracao', 'Frenagem', 'Suspensao', 'Dinamico', 'Outro')),
    piloto       VARCHAR(100) NOT NULL,
    duracao_min  INT          NOT NULL CHECK (duracao_min > 0),
    distancia_km NUMERIC(7,2) NOT NULL DEFAULT 0 CHECK (distancia_km >= 0),
    observacoes  VARCHAR(300)
);

-- Tabela associativa do relacionamento N:N entre teste e peca
CREATE TABLE teste_peca (
    id_teste           INT,
    id_peca            INT,
    situacao           VARCHAR(12) NOT NULL
                       CHECK (situacao IN ('OK', 'Desgastada', 'Falhou')),
    quantidade_trocada INT         NOT NULL DEFAULT 0 CHECK (quantidade_trocada >= 0),
    PRIMARY KEY (id_teste, id_peca),
    FOREIGN KEY (id_teste) REFERENCES teste (id_teste) ON DELETE CASCADE,
    FOREIGN KEY (id_peca)  REFERENCES peca (id_peca)
);
