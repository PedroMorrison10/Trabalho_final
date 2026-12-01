"""BajaTrack - aplicacao de terminal (CLI) ligada ao PostgreSQL.

Regras na aplicacao:
  RN04: so troca peca se houver estoque suficiente; a baixa do estoque
        ocorre na mesma transacao do registro da troca.
  RN05: a data do teste nao pode ser futura.
As demais restricoes (UNIQUE, CHECK, PK, FK) estao no banco (01_criacao_tabelas.sql).
"""
import os
import sys
from datetime import date
from decimal import Decimal, InvalidOperation

import psycopg2
from psycopg2 import errors
from dotenv import load_dotenv

load_dotenv()

TIPOS_TESTE = ["Enduro", "Aceleracao", "Frenagem", "Suspensao", "Dinamico", "Outro"]
SITUACOES = ["OK", "Desgastada", "Falhou"]


class RegraNegocio(Exception):
    """Erro de regra de negocio (mensagem mostrada ao usuario)."""


def conectar():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "bajatrack"),
        user=os.getenv("DB_USER", "bajatrack"),
        password=os.getenv("DB_PASSWORD", ""),
    )


# ---------------------------------------------------------------- entrada
def ler_texto(msg, obrigatorio=True, max_len=None):
    while True:
        valor = input(msg).strip()
        if not valor and obrigatorio:
            print("  Campo obrigatorio.")
        elif max_len and len(valor) > max_len:
            print(f"  Maximo de {max_len} caracteres.")
        else:
            return valor or None


def ler_inteiro(msg, minimo=None):
    while True:
        try:
            valor = int(input(msg).strip())
        except ValueError:
            print("  Digite um numero inteiro.")
            continue
        if minimo is not None and valor < minimo:
            print(f"  O valor deve ser pelo menos {minimo}.")
            continue
        return valor


def ler_decimal(msg, minimo=Decimal("0")):
    while True:
        try:
            valor = Decimal(input(msg).strip().replace(",", "."))
        except InvalidOperation:
            print("  Digite um numero valido.")
            continue
        if valor < minimo:
            print(f"  O valor deve ser pelo menos {minimo}.")
            continue
        return valor


def ler_data(msg):
    while True:
        try:
            return date.fromisoformat(input(msg).strip())
        except ValueError:
            print("  Use o formato AAAA-MM-DD.")


def ler_opcao(msg, opcoes):
    print(f"  Opcoes: {', '.join(opcoes)}")
    while True:
        valor = input(msg).strip().lower()
        for o in opcoes:
            if o.lower() == valor:
                return o
        print("  Opcao invalida.")


# ---------------------------------------------------------------- funcoes
def cadastrar_peca(conn):
    print("\n--- Cadastrar peca ---")
    codigo = ler_texto("Codigo: ", max_len=30)
    nome = ler_texto("Nome: ", max_len=100)
    subsistema = ler_texto("Subsistema: ", max_len=40)
    estoque = ler_inteiro("Quantidade em estoque: ", minimo=0)
    custo = ler_decimal("Custo unitario (R$): ")
    with conn, conn.cursor() as cur:
        try:
            cur.execute(
                """INSERT INTO peca (codigo, nome, subsistema, quantidade_estoque, custo_unitario)
                   VALUES (%s, %s, %s, %s, %s) RETURNING id_peca""",
                (codigo, nome, subsistema, estoque, custo),
            )
        except errors.UniqueViolation:
            raise RegraNegocio("Ja existe uma peca com esse codigo.")
        print(f"Peca cadastrada com id {cur.fetchone()[0]}.")


def listar_pecas(conn):
    print("\n--- Pecas e estoque ---")
    with conn.cursor() as cur:
        cur.execute(
            """SELECT id_peca, codigo, nome, subsistema, quantidade_estoque, custo_unitario
               FROM peca ORDER BY subsistema, nome"""
        )
        linhas = cur.fetchall()
    print(f"{'ID':<4}{'Codigo':<10}{'Nome':<26}{'Subsistema':<14}{'Estoque':>8}{'Custo':>10}")
    for i, c, n, s, q, v in linhas:
        print(f"{i:<4}{c:<10}{n:<26}{s:<14}{q:>8}{v:>10.2f}")
    if not linhas:
        print("Nenhuma peca cadastrada.")


def registrar_teste(conn):
    print("\n--- Registrar teste ---")
    data = ler_data("Data (AAAA-MM-DD): ")
    if data > date.today():
        raise RegraNegocio("A data do teste nao pode ser futura.")
    tipo = ler_opcao("Tipo: ", TIPOS_TESTE)
    piloto = ler_texto("Piloto: ", max_len=100)
    duracao = ler_inteiro("Duracao (min): ", minimo=1)
    distancia = ler_decimal("Distancia (km): ")
    obs = ler_texto("Observacoes (opcional): ", obrigatorio=False, max_len=300)
    with conn, conn.cursor() as cur:
        cur.execute(
            """INSERT INTO teste (data_teste, tipo_teste, piloto, duracao_min, distancia_km, observacoes)
               VALUES (%s, %s, %s, %s, %s, %s) RETURNING id_teste""",
            (data, tipo, piloto, duracao, distancia, obs),
        )
        print(f"Teste registrado com id {cur.fetchone()[0]}.")


def registrar_peca_no_teste(conn):
    print("\n--- Registrar peca avaliada em um teste ---")
    id_teste = ler_inteiro("ID do teste: ", minimo=1)
    id_peca = ler_inteiro("ID da peca: ", minimo=1)
    situacao = ler_opcao("Situacao: ", SITUACOES)
    trocadas = ler_inteiro("Quantidade trocada: ", minimo=0)

    # Tudo na mesma transacao: se algo falhar, nada e gravado.
    with conn, conn.cursor() as cur:
        cur.execute("SELECT 1 FROM teste WHERE id_teste = %s", (id_teste,))
        if cur.fetchone() is None:
            raise RegraNegocio("Teste nao encontrado.")

        # Trava a linha da peca para evitar baixa simultanea
        cur.execute(
            "SELECT nome, quantidade_estoque FROM peca WHERE id_peca = %s FOR UPDATE",
            (id_peca,),
        )
        peca = cur.fetchone()
        if peca is None:
            raise RegraNegocio("Peca nao encontrada.")
        nome, estoque = peca

        # RN04: estoque suficiente
        if trocadas > estoque:
            raise RegraNegocio(
                f"Estoque insuficiente de '{nome}': disponivel {estoque}, solicitado {trocadas}."
            )

        try:
            cur.execute(
                """INSERT INTO teste_peca (id_teste, id_peca, situacao, quantidade_trocada)
                   VALUES (%s, %s, %s, %s)""",
                (id_teste, id_peca, situacao, trocadas),
            )
        except errors.UniqueViolation:
            raise RegraNegocio("Essa peca ja foi registrada nesse teste.")

        cur.execute(
            "UPDATE peca SET quantidade_estoque = quantidade_estoque - %s WHERE id_peca = %s",
            (trocadas, id_peca),
        )
    print(f"Registrado. Estoque de '{nome}': {estoque} -> {estoque - trocadas}.")


def historico_peca(conn):
    print("\n--- Historico de uma peca ---")
    id_peca = ler_inteiro("ID da peca: ", minimo=1)
    with conn.cursor() as cur:
        cur.execute("SELECT codigo, nome FROM peca WHERE id_peca = %s", (id_peca,))
        peca = cur.fetchone()
        if peca is None:
            raise RegraNegocio("Peca nao encontrada.")
        cur.execute(
            """SELECT t.id_teste, t.data_teste, t.tipo_teste, tp.situacao, tp.quantidade_trocada
               FROM teste_peca AS tp
               INNER JOIN teste AS t ON tp.id_teste = t.id_teste
               WHERE tp.id_peca = %s
               ORDER BY t.data_teste DESC""",
            (id_peca,),
        )
        linhas = cur.fetchall()
    print(f"Peca: {peca[0]} - {peca[1]}")
    if not linhas:
        print("Essa peca ainda nao passou por nenhum teste.")
    for id_t, data, tipo, sit, qtd in linhas:
        print(f"  Teste {id_t} | {data} | {tipo:<10} | {sit:<10} | trocadas: {qtd}")


def listar_testes(conn):
    print("\n--- Testes e pecas avaliadas ---")
    with conn.cursor() as cur:
        cur.execute(
            """SELECT t.id_teste, t.data_teste, t.tipo_teste, t.piloto, t.duracao_min,
                      t.distancia_km, p.nome, tp.situacao, tp.quantidade_trocada
               FROM teste AS t
               LEFT JOIN teste_peca AS tp ON tp.id_teste = t.id_teste
               LEFT JOIN peca AS p ON p.id_peca = tp.id_peca
               ORDER BY t.data_teste DESC, t.id_teste, p.nome"""
        )
        linhas = cur.fetchall()
    atual = None
    for id_t, data, tipo, piloto, dur, dist, pnome, sit, qtd in linhas:
        if id_t != atual:
            atual = id_t
            print(f"\nTeste {id_t} | {data} | {tipo} | piloto: {piloto} | {dur} min | {dist} km")
        if pnome:
            print(f"    - {pnome}: {sit} (trocadas: {qtd})")
        else:
            print("    (nenhuma peca registrada)")
    if not linhas:
        print("Nenhum teste registrado.")


def confirmar(msg):
    while True:
        r = input(f"{msg} (s/n): ").strip().lower()
        if r in ("s", "n"):
            return r == "s"
        print("  Digite s ou n.")


def excluir_peca(conn):
    print("\n--- Excluir peca ---")
    id_peca = ler_inteiro("ID da peca: ", minimo=1)
    with conn, conn.cursor() as cur:
        cur.execute(
            "SELECT codigo, nome FROM peca WHERE id_peca = %s FOR UPDATE", (id_peca,)
        )
        peca = cur.fetchone()
        if peca is None:
            raise RegraNegocio("Peca nao encontrada.")
        cur.execute("SELECT COUNT(*) FROM teste_peca WHERE id_peca = %s", (id_peca,))
        usos = cur.fetchone()[0]
        if usos > 0:
            pergunta = (
                f"'{peca[1]}' aparece em {usos} teste(s). "
                "Apagar a peca e esses registros nos testes?"
            )
        else:
            pergunta = f"Apagar a peca '{peca[1]}' ({peca[0]})?"
        if not confirmar(pergunta):
            print("Cancelado.")
            return
        # Na mesma transacao: primeiro os vinculos, depois a peca
        cur.execute("DELETE FROM teste_peca WHERE id_peca = %s", (id_peca,))
        cur.execute("DELETE FROM peca WHERE id_peca = %s", (id_peca,))
    print(f"Peca '{peca[1]}' apagada.")


def excluir_teste(conn):
    print("\n--- Excluir teste ---")
    id_teste = ler_inteiro("ID do teste: ", minimo=1)
    with conn, conn.cursor() as cur:
        cur.execute(
            "SELECT data_teste, tipo_teste FROM teste WHERE id_teste = %s FOR UPDATE",
            (id_teste,),
        )
        teste = cur.fetchone()
        if teste is None:
            raise RegraNegocio("Teste nao encontrado.")
        cur.execute(
            "SELECT COUNT(*) FROM teste_peca WHERE id_teste = %s", (id_teste,)
        )
        qtd = cur.fetchone()[0]
        if not confirmar(
            f"Apagar o teste {id_teste} ({teste[0]}, {teste[1]}) e seus {qtd} registro(s) de pecas?"
        ):
            print("Cancelado.")
            return
        devolver = confirmar("Devolver ao estoque as pecas trocadas nesse teste?")
        if devolver:
            cur.execute(
                """UPDATE peca AS p
                   SET quantidade_estoque = p.quantidade_estoque + tp.quantidade_trocada
                   FROM teste_peca AS tp
                   WHERE tp.id_peca = p.id_peca AND tp.id_teste = %s""",
                (id_teste,),
            )
        # teste_peca e apagada junto (ON DELETE CASCADE no banco)
        cur.execute("DELETE FROM teste WHERE id_teste = %s", (id_teste,))
    print(f"Teste {id_teste} apagado.")


MENU = {
    "1": ("Cadastrar peca", cadastrar_peca),
    "2": ("Consultar pecas e estoque", listar_pecas),
    "3": ("Registrar teste", registrar_teste),
    "4": ("Registrar peca avaliada em um teste", registrar_peca_no_teste),
    "5": ("Consultar historico de uma peca", historico_peca),
    "6": ("Consultar testes e pecas avaliadas", listar_testes),
    "7": ("Excluir peca", excluir_peca),
    "8": ("Excluir teste", excluir_teste),
    "0": ("Sair", None),
}


def main():
    try:
        conn = conectar()
    except psycopg2.OperationalError as e:
        print("Nao foi possivel conectar ao PostgreSQL. Confira o arquivo .env.")
        print(str(e).strip())
        sys.exit(1)

    try:
        while True:
            print("\n=== BajaTrack ===")
            for k, (titulo, _) in MENU.items():
                print(f"{k} - {titulo}")
            opcao = input("Escolha: ").strip()
            if opcao == "0":
                break
            if opcao not in MENU:
                print("Opcao invalida.")
                continue
            try:
                MENU[opcao][1](conn)
            except RegraNegocio as e:
                print(f"Erro: {e}")
            except psycopg2.Error as e:
                conn.rollback()
                print(f"Erro no banco de dados: {e.pgerror or e}")
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        conn.close()


if __name__ == "__main__":
    main()
