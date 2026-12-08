CREATE TABLE clientes (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 nome text NOT NULL CHECK (length(trim(nome)) BETWEEN 2 AND 120),
 email text NOT NULL UNIQUE
);
CREATE TABLE encomendas (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 cliente_id bigint NOT NULL REFERENCES clientes,
 codigo text NOT NULL UNIQUE,
 descricao text NOT NULL CHECK (length(trim(descricao)) BETWEEN 2 AND 200),
 destino text NOT NULL CHECK (length(trim(destino)) BETWEEN 3 AND 240),
 status text NOT NULL DEFAULT 'REGISTERED' CHECK (status IN ('REGISTERED','IN_TRANSIT','OUT_FOR_DELIVERY','DELIVERED')),
 atualizado_em timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE eventos (
 id uuid PRIMARY KEY,
 encomenda_id bigint NOT NULL REFERENCES encomendas,
 original jsonb NOT NULL,
 traduzido jsonb,
 n8n_payload jsonb,
 etapa text NOT NULL DEFAULT 'PENDENTE',
 publicado boolean NOT NULL DEFAULT false,
 erro text,
 criado_em timestamptz NOT NULL DEFAULT now(),
 confirmado_em timestamptz
);
CREATE TABLE historico (
 evento_id uuid PRIMARY KEY REFERENCES eventos,
 encomenda_id bigint NOT NULL REFERENCES encomendas,
 status text NOT NULL,
 local text NOT NULL,
 ocorrido_em timestamptz NOT NULL,
 origem text NOT NULL,
 registrado_em timestamptz NOT NULL DEFAULT now()
);
INSERT INTO clientes(nome,email) VALUES
 ('Cliente Demonstração','cliente@example.test'),
 ('Cliente Apresentação','apresentacao@example.test');
INSERT INTO encomendas(cliente_id,codigo,descricao,destino) VALUES
 (1,'G6-DEMO-001','Livros para estudo','Goiânia - GO'),
 (2,'G6-DEMO-002','Materiais de escritório','Anápolis - GO');
