BAJATRACK

Aplicacao de terminal em Python que registra pecas e testes do prototipo da equipe Baja UFSCar. Os dados ficam em um banco PostgreSQL. Projeto da disciplina Topicos em Bancos de Dados e Engenharia de Software.


AMBIENTE USADO

Sistema operacional: Windows 10 (10.0.19045)
Python: 3.15.2
PostgreSQL: 19.0
psycopg2-binary: 2.9.13
python-dotenv: 1.2.4


ARQUIVOS

01_criacao_tabelas.sql - cria as tabelas e restricoes (DDL)
02_dados_iniciais.sql - insere os dados de teste (DML)
app.py - aplicacao de terminal


COMO EXECUTAR

1. Criar usuario e banco. No psql, como administrador (postgres):

    CREATE USER bajatrack WITH PASSWORD 'sua_senha';
    CREATE DATABASE bajatrack OWNER bajatrack;

2. Rodar o script que cria as tabelas, em um terminal aberto na pasta do projeto:

    psql -h localhost -U bajatrack -d bajatrack -f 01_criacao_tabelas.sql
    

3. Rodar o script que insere os dados de teste (depois do anterior):

    psql -h localhost -U bajatrack -d bajatrack -f 02_dados_iniciais.sql

4. Instalar as dependencias:

    python -m pip install psycopg2-binary python-dotenv

5. Criar o arquivo .env na pasta do projeto, com a senha definida no passo 1:

    DB_HOST=localhost
    DB_PORT=5432
    DB_NAME=bajatrack
    DB_USER=bajatrack
    DB_PASSWORD=sua_senha

O arquivo .gitignore ja ignora o .env, entao ele nao vai para o GitHub.

6. Executar a aplicacao:

    python app.py


BANCO DE DADOS

Tres tabelas: peca, teste e teste_peca (liga teste e peca, com chave primaria composta). As restricoes (PRIMARY KEY, FOREIGN KEY, UNIQUE, NOT NULL e CHECK) estao no arquivo 01_criacao_tabelas.sql.

Regras na aplicacao: a data do teste nao pode ser futura, e so se troca uma peca se houver estoque suficiente, com a baixa no estoque feita na mesma transacao.


INTEGRANTES

Pedro Nasario Lugli
Pedro Duarte Morrison
Thiago Rodrigues Navarro Hernandes
