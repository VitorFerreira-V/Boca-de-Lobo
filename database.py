import sqlite3

# Função para criar e retornar a conexão com o banco
def conectar_banco():
    conexao = sqlite3.connect("Boca_de_Lobo.db", timeout=10)
    return conexao

def inicializar_banco():
    conexao = conectar_banco()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_completo TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL,
            bairro TEXT NOT NULL,
            genero TEXT NOT NULL,
            data_nascimento TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            ativo INTEGER NOT NULL DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ocorrencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email_criador TEXT NOT NULL,
            nome_criador TEXT NOT NULL,
            bairro TEXT NOT NULL,
            rua TEXT NOT NULL,
            tipo TEXT NOT NULL,
            nivel_agua TEXT NOT NULL,
            urgencia TEXT NOT NULL DEFAULT 'Média',
            status_equipe TEXT NOT NULL DEFAULT 'Pendente',
            horario TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_interno (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_remetente TEXT NOT NULL,
            cargo_remetente TEXT NOT NULL,
            mensagem TEXT NOT NULL,
            horario TEXT NOT NULL
        )
    """)
    conexao.commit()
    conexao.close()
