CREATE DATABASE rastreamento OWNER logistica;
\connect rastreamento
CREATE TABLE atualizacoes (
 evento_id uuid PRIMARY KEY,
 codigo text NOT NULL,
 status text NOT NULL CHECK (status IN ('IN_TRANSIT','OUT_FOR_DELIVERY','DELIVERED')),
 local text NOT NULL,
 ocorrido_em timestamptz NOT NULL,
 origem text NOT NULL CHECK (origem='n8n'),
 registrado_em timestamptz NOT NULL DEFAULT now()
);
