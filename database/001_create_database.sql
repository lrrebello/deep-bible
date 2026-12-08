-- Execute como administrador do PostgreSQL.
-- Troque a senha antes de executar.
CREATE USER biblia_app WITH PASSWORD 'troque_esta_senha';
CREATE DATABASE biblia_estudos OWNER biblia_app;
