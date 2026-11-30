import hashlib
from database import conectar_banco

def gerar_hash(senha):
    return hashlib.sha256(senha.strip().encode("utf-8")).hexdigest()

def BuscarUsuarioPorEmail(email):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    cursor.execute(
        "SELECT id, nome_completo, senha, role, email, bairro, genero, data_nascimento FROM usuarios WHERE email = ? AND ativo = 1",
        (email.lower().strip(),),
    )
    usuario = cursor.fetchone()
    conexao.close()
    return usuario

def SalvarUsuario(nome_completo, email, senha_pura, bairro, genero, data_nascimento, role="user"):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    email_limpo = email.lower().strip()

    if email_limpo == "gabrielinsodre6@gmail.com":
        role = "super_admin"
    else:
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        total_usuarios = cursor.fetchone()[0]
        if total_usuarios == 0:
            role = "super_admin"

    senha_hash = gerar_hash(senha_pura)

    try:
        cursor.execute(
            """
                INSERT INTO usuarios (nome_completo, email, senha, bairro, genero, data_nascimento, role, ativo)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (nome_completo, email_limpo, senha_hash, bairro, genero, data_nascimento, role),
        )
        conexao.commit()
        conexao.close()
        print(f"\n[SUCESSO] Utilizador '{nome_completo}' registado como [{role}]!")
        return BuscarUsuarioPorEmail(email_limpo)

    except sqlite3.IntegrityError:
        conexao.close()
        print("\n[ERRO] Este e-mail já está registado!")
        return None
    except Exception as e:
        conexao.close()
        print(f"\n[ERRO] Erro ao registar: {e}")
        return None

def FazerLogin(email, senha_digitada):
    email_limpo = email.lower().strip()
    senha_digitada_hash = gerar_hash(senha_digitada.strip())

    usuario = BuscarUsuarioPorEmail(email_limpo)
    if not usuario:
        print("\n[ERRO] E-mail ou palavra-passe incorretos!")
        return None

    id_usr, nome, senha_cadastrada, role, email_bd, bairro, genero, nascimento = usuario

    if senha_digitada_hash == senha_cadastrada:
        print(f"\n[SUCESSO] Login realizado com sucesso! Bem-vindo(a), {nome} ({role})!")
        return usuario
    else:
        print("\n[ERRO] E-mail ou palavra-passe incorretos!")
        return None

def AtualizarDadosPerfil(user_id, novo_nome, novo_bairro, novo_genero, nova_data_nascimento):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
                UPDATE usuarios
                SET nome_completo = ?, bairro = ?, genero = ?, data_nascimento = ?
                WHERE id = ? AND ativo = 1
            """,
            (novo_nome, novo_bairro, novo_genero, nova_data_nascimento, user_id),
        )
        conexao.commit()
        print("\n[SUCESSO] Dados do perfil atualizados com sucesso!")
        cursor.execute(
            "SELECT id, nome_completo, senha, role, email, bairro, genero, data_nascimento FROM usuarios WHERE id = ? AND ativo = 1",
            (user_id,),
        )
        usuario_atualizado = cursor.fetchone()
        conexao.close()
        return usuario_atualizado
    except Exception as e:
        conexao.close()
        print(f"\n[ERRO] Não foi possível atualizar o perfil: {e}")
        return None

def AlterarEmail(user_id, senha_atual, novo_email):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    email_limpo = novo_email.lower().strip()

    if "@" not in email_limpo or "." not in email_limpo:
        conexao.close()
        print("\n[ERRO] Novo e-mail inválido.")
        return False

    cursor.execute("SELECT senha FROM usuarios WHERE id = ? AND ativo = 1", (user_id,))
    linha = cursor.fetchone()

    if not linha or gerar_hash(senha_atual) != linha[0]:
        conexao.close()
        print("\n[ERRO] Senha atual incorreta.")
        return False

    try:
        cursor.execute("UPDATE usuarios SET email = ? WHERE id = ?", (email_limpo, user_id))
        conexao.commit()
        print("\n[SUCESSO] E-mail alterado com sucesso!")
        cursor.execute(
            "SELECT id, nome_completo, senha, role, email, bairro, genero, data_nascimento FROM usuarios WHERE id = ? AND ativo = 1",
            (user_id,),
        )
        res = cursor.fetchone()
        conexao.close()
        return res
    except Exception as e:
        conexao.close()
        print(f"\n[ERRO] Erro ao alterar e-mail: {e}")
        return False

def AlterarSenha(user_id, senha_atual, nova_senha):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    cursor.execute("SELECT senha FROM usuarios WHERE id = ? AND ativo = 1", (user_id,))
    linha = cursor.fetchone()
    if not linha or gerar_hash(senha_atual) != linha[0]:
        conexao.close()
        return False
    cursor.execute("UPDATE usuarios SET senha = ? WHERE id = ?", (gerar_hash(nova_senha), user_id))
    conexao.commit()
    conexao.close()
    return True

def ListarUsuarios():
    conexao = conectar_banco()
    cursor = conexao.cursor()
    cursor.execute("SELECT id, nome_completo, email, bairro, genero, data_nascimento, role FROM usuarios WHERE ativo = 1")
    usuarios = cursor.fetchall()
    conexao.close()

    if not usuarios:
        print("\nNenhum utilizador registado.")
        return False

    print("\n" + "=" * 105)
    print(f"{'ID':<4} | {'NOME':<18} | {'EMAIL':<22} | {'BAIRRO':<12} | {'GÊNERO':<15} | {'NASCIMENTO':<10} | {'PERFIL':<12}")
    print("=" * 105)

    for usr in usuarios:
        id_usr, nome, email, bairro, genero, nascimento, role = usr
        print(f"{id_usr:<4} | {nome:<18} | {email:<22} | {bairro:<12} | {genero:<15} | {nascimento:<10} | {role:<12}")
    print("=" * 105)
    return True

def TornarSuperAdmin(user_id):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT nome_completo, role FROM usuarios WHERE id = ? AND ativo = 1", (user_id,))
        usuario = cursor.fetchone()
        if usuario:
            nome, role_atual = usuario
            if role_atual == "super_admin":
                print(f"\n[AVISO] O utilizador '{nome}' (ID: {user_id}) já é Super Administrador!")
            else:
                cursor.execute("UPDATE usuarios SET role = 'super_admin' WHERE id = ?", (user_id,))
                conexao.commit()
                print(f"\n[SUCESSO] Utilizador '{nome}' (ID: {user_id}) foi promovido a Super Administrador!")
        else:
            print(f"\n[ERRO] Nenhum utilizador encontrado com o ID {user_id}.")
    except Exception as e:
        print(f"\n[ERRO] Erro ao promover: {e}")
    finally:
        conexao.close()

def TornarAdmin(user_id):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT nome_completo, role FROM usuarios WHERE id = ? AND ativo = 1", (user_id,))
        usuario = cursor.fetchone()
        if usuario:
            nome, role_atual = usuario
            if role_atual in ["admin", "super_admin"]:
                print(f"\n[AVISO] O utilizador '{nome}' (ID: {user_id}) já é Administrador ou Super Admin!")
            else:
                cursor.execute("UPDATE usuarios SET role = 'admin' WHERE id = ?", (user_id,))
                conexao.commit()
                print(f"\n[SUCESSO] Utilizador '{nome}' (ID: {user_id}) promovido a Administrador!")
        else:
            print(f"\n[ERRO] Nenhum utilizador encontrado com o ID {user_id}.")
    except Exception as e:
        print(f"\n[ERRO] Erro ao promover: {e}")
    finally:
        conexao.close()

def TornarPrefeitura(user_id):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT nome_completo, role FROM usuarios WHERE id = ? AND ativo = 1", (user_id,))
        usuario = cursor.fetchone()
        if usuario:
            nome, role_atual = usuario
            if role_atual == "prefeitura":
                print(f"\n[AVISO] O utilizador '{nome}' já possui acesso da Prefeitura!")
            else:
                cursor.execute("UPDATE usuarios SET role = 'prefeitura' WHERE id = ?", (user_id,))
                conexao.commit()
                print(f"\n[SUCESSO] Utilizador '{nome}' agora possui o cargo de Prefeitura!")
        else:
            print(f"\n[ERRO] Nenhum utilizador encontrado com o ID {user_id}.")
    except Exception as e:
        print(f"\n[ERRO] Erro: {e}")
    finally:
        conexao.close()

def RebaixarParaCidadao(user_id):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT nome_completo, email, role FROM usuarios WHERE id = ? AND ativo = 1", (user_id,))
        usuario = cursor.fetchone()
        if usuario:
            nome, email_usr, role_atual = usuario
            if email_usr == "gabrielinsodre6@gmail.com":
                print("\n[ERRO] Não é possível alterar o cargo do Super Admin principal.")
                return
            if role_atual == "user":
                print(f"\n[AVISO] O utilizador '{nome}' já é Cidadão comum.")
            else:
                cursor.execute("UPDATE usuarios SET role = 'user' WHERE id = ?", (user_id,))
                conexao.commit()
                print(f"\n[SUCESSO] O cargo de '{nome}' foi alterado para Cidadão!")
        else:
            print(f"\n[ERRO] Utilizador não encontrado.")
    except Exception as e:
        print(f"\n[ERRO] {e}")
    finally:
        conexao.close()

def ExcluirUsuario(user_id):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT nome_completo, email, ativo FROM usuarios WHERE id = ?", (user_id,))
        usuario = cursor.fetchone()
        if usuario:
            nome, email_usr, status_ativo = usuario
            if email_usr == "gabrielinsodre6@gmail.com":
                print("\n[ERRO] Não é possível excluir o Super Admin principal.")
                return
            if status_ativo == 0:
                print(f"\n[AVISO] O utilizador '{nome}' já está inativo.")
            else:
                cursor.execute("UPDATE usuarios SET ativo = 0 WHERE id = ?", (user_id,))
                conexao.commit()
                print(f"\n[SUCESSO] Utilizador '{nome}' desativado com sucesso!")
        else:
            print(f"\n[ERRO] Utilizador não encontrado.")
    except Exception as e:
        print(f"\n[ERRO] {e}")
    finally:
        conexao.close()
