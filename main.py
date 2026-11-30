import datetime
from database import inicializar_banco, conectar_banco
from auth import (
    SalvarUsuario, FazerLogin, AtualizarDadosPerfil, AlterarEmail,
    AlterarSenha, ListarUsuarios, TornarSuperAdmin, TornarAdmin,
    TornarPrefeitura, RebaixarParaCidadao, ExcluirUsuario
)

# Inicializa o banco ao iniciar o programa
inicializar_banco()

class Ocorrencia:
    def __init__(self, id_ocorrencia, email_criador, nome_criador, bairro, rua, tipo, nivel_agua, urgencia="Média", status_equipe="Pendente", horario=None):
        self.id = id_ocorrencia
        self.email_criador = email_criador
        self.nome_criador = nome_criador
        self.bairro = bairro
        self.rua = rua
        self.tipo = tipo
        self.nivel_agua = nivel_agua
        self.urgencia = urgencia
        self.status_equipe = status_equipe
        self.horario = horario or datetime.datetime.now().strftime("%H:%M:%S - %d/%m/%Y")

    def __str__(self):
        return (
            f"OCORRÊNCIA #{self.id} | CRIADO POR: {self.nome_criador} ({self.horario})\n"
            f"   - Local: Bairro/Região {self.bairro}, Rua {self.rua}\n"
            f"   - Tipo: {self.tipo}\n"
            f"   - Detalhes/Risco: {self.nivel_agua}\n"
            f"   - Nível de Urgência: {self.urgencia}\n"
            f"   - Status: {self.status_equipe}"
        )

    def elevar_urgencia(self):
        self.urgencia = "CRÍTICO"
        self._salvar_alteracao()
        return "[ATUALIZADO] Urgência alterada para CRÍTICO!"

    def reduzir_urgencia(self):
        self.urgencia = "Baixa"
        self._salvar_alteracao()
        return "[ATUALIZADO] Urgência alterada para Baixa."

    def acionar_equipe(self):
        self.status_equipe = "Em Deslocamento"
        self._salvar_alteracao()
        return "[ACIONADO] Equipe de campo em deslocamento!"

    def marcar_resolvido(self):
        self.status_equipe = "Resolvido"
        self._salvar_alteracao()
        return "[FINALIZADO] Ocorrência marcada como Resolvida!"

    def _salvar_alteracao(self):
        conexao = conectar_banco()
        cursor = conexao.cursor()
        cursor.execute(
            "UPDATE ocorrencias SET urgencia = ?, status_equipe = ? WHERE id = ?",
            (self.urgencia, self.status_equipe, self.id),
        )
        conexao.commit()
        conexao.close()

def _linha_para_ocorrencia(linha):
    return Ocorrencia(
        linha[0], linha[1], linha[2], linha[3], linha[4],
        linha[5], linha[6], urgencia=linha[7], status_equipe=linha[8], horario=linha[9]
    )

COLUNAS_OCORRENCIA = "id, email_criador, nome_criador, bairro, rua, tipo, nivel_agua, urgencia, status_equipe, horario"

class SistemaSalaSituacao:
    def _inserir_ocorrencia(self, ocorrencia):
        conexao = conectar_banco()
        cursor = conexao.cursor()
        cursor.execute(
            """
                INSERT INTO ocorrencias
                (email_criador, nome_criador, bairro, rua, tipo, nivel_agua, urgencia, status_equipe, horario)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (ocorrencia.email_criador, ocorrencia.nome_criador, ocorrencia.bairro,
             ocorrencia.rua, ocorrencia.tipo, ocorrencia.nivel_agua,
             ocorrencia.urgencia, ocorrencia.status_equipe, ocorrencia.horario),
        )
        conexao.commit()
        ocorrencia.id = cursor.lastrowid
        conexao.close()

    def _listar_ocorrencias(self):
        conexao = conectar_banco()
        cursor = conexao.cursor()
        cursor.execute(f"SELECT {COLUNAS_OCORRENCIA} FROM ocorrencias ORDER BY id")
        linhas = cursor.fetchall()
        conexao.close()
        return [_linha_para_ocorrencia(l) for l in linhas]

    def registrar_chamado(self, usuario):
        print("\n--- NOVO REGISTRO DE CHAMADO ---")
        bairro = input("Bairro: ").strip()
        rua = input("Rua / Ponto de Referência: ").strip()
        print("\nTipos de Incidente comuns:")
        print("1. Alagamento | 2. Bueiro Entupido | 3. Risco de Desabamento | 4. Outro")
        tipo = input("Tipo de incidente: ").strip()
        nivel_agua = input("Nível da água / Gravidade inicial (Ex: Baixo, Médio, Alto): ").strip()

        nova_ocorrencia = Ocorrencia(None, usuario[4], usuario[1], bairro, rua, tipo, nivel_agua)
        self._inserir_ocorrencia(nova_ocorrencia)
        print(f"\n[SUCESSO] Chamado #{nova_ocorrencia.id} registado com sucesso às {nova_ocorrencia.horario}!")

    def reportar_problema(self, usuario):
        print("\n" + "=" * 10 + " REPORTAR PROBLEMA " + "=" * 10)
        print("1. Reportar Problema (Bueiro entupido, alagamento, lixo...)")
        print("2. Denunciar Vandalismo em Bueiro (Urgência ALTA automática)")
        sub_op = input("Escolha uma opção (1-2): ").strip()

        if sub_op == "2":
            self.denunciar_vandalismo(usuario)
            return

        regiao = input("Região / Bairro: ").strip()
        rua = input("Rua / Ponto de Referência: ").strip()
        print("\nTipo de Problema:")
        print("1. Alagamento | 2. Bueiro Entupido | 3. Canal Sujo / Lixo | 4. Outro")
        tipo_op = input("Escolha (1-4): ").strip()
        tipo_map = {"1": "Alagamento", "2": "Bueiro Entupido", "3": "Canal Sujo / Lixo", "4": "Problema Relatado"}
        tipo_escolhido = tipo_map.get(tipo_op, "Problema Relatado")

        print("\nNível de urgência:\n1. ALTA\n2. MÉDIA\n3. BAIXA")
        escolha_urgencia = input("Escolha o nível (1-3): ").strip()
        nivel_map = {"1": "ALTA", "2": "MÉDIA", "3": "BAIXA"}
        urgencia_escolhida = nivel_map.get(escolha_urgencia, "MÉDIA")

        descricao = input("Descrição (Conte o que está acontecendo no local): ").strip()

        nova_ocorrencia = Ocorrencia(None, usuario[4], usuario[1], regiao, rua or "Não informada", tipo_escolhido, descricao)
        nova_ocorrencia.urgencia = urgencia_escolhida
        self._inserir_ocorrencia(nova_ocorrencia)
        print(f"\n[SUCESSO] Reclamação enviada com sucesso! Protocolo #{nova_ocorrencia.id}")

    def denunciar_vandalismo(self, usuario):
        print("\n" + "=" * 10 + " DENÚNCIA: VANDALISMO NO BUEIRO " + "=" * 10)
        regiao = input("Região / Bairro do ocorrido: ").strip()
        rua = input("Rua ou Ponto de Referência: ").strip()
        detalhes = input("Descreva o ato (Ex: tampa roubada, quebrada intencionalmente): ").strip()

        nova_ocorrencia = Ocorrencia(None, usuario[4], usuario[1], regiao, rua, "Vandalismo em Bueiro", detalhes)
        nova_ocorrencia.urgencia = "ALTA"
        self._inserir_ocorrencia(nova_ocorrencia)
        print(f"\n[SUCESSO] Denúncia de vandalismo registrada com urgência ALTA! Protocolo #{nova_ocorrencia.id}")

    def ver_meus_relatos(self, email_usuario):
        print("\n" + "=" * 50 + "\n           MEUS RELATOS E DENÚNCIAS           \n" + "=" * 50)
        meus_chamados = [o for o in self._listar_ocorrencias() if o.email_criador == email_usuario]
        if not meus_chamados:
            print("Ainda não registou nenhum relato ou denúncia.")
            print("=" * 50)
            return
        for ocorrencia in meus_chamados:
            print(f"\n{ocorrencia}\n" + "-" * 50)

    def exibir_informacoes_gerais(self, titulo, mensagem):
        print(f"\n" + "=" * 50 + f"\n {titulo.upper()} \n" + "=" * 50 + f"\n{mensagem}\n" + "=" * 50)

    def _encontrar_ocorrencia(self, id_busca):
        conexao = conectar_banco()
        cursor = conexao.cursor()
        cursor.execute(f"SELECT {COLUNAS_OCORRENCIA} FROM ocorrencias WHERE id = ?", (id_busca,))
        linha = cursor.fetchone()
        conexao.close()
        return _linha_para_ocorrencia(linha) if linha else None

    def atualizar_ocorrencia(self):
        print("\n--- RESPOSTA RÁPIDA / ATUALIZAR OCORRÊNCIA ---")
        conexao = conectar_banco()
        cursor = conexao.cursor()
        cursor.execute("SELECT COUNT(*) FROM ocorrencias")
        total = cursor.fetchone()[0]
        conexao.close()

        if total == 0:
            print("[AVISO] Nenhuma ocorrência registada até o momento.")
            return

        entrada_id = input("Digite o ID do chamado que deseja atualizar: ").strip()
        if not entrada_id.isdigit():
            print("[ERRO] Por favor, digite apenas números para o ID.")
            return

        ocorrencia = self._encontrar_ocorrencia(int(entrada_id))
        if ocorrencia is None:
            print("[ERRO] Chamado não encontrado.")
            return

        print(f"\nOcorrência encontrada: #{ocorrencia.id} - {ocorrencia.bairro} ({ocorrencia.rua})")
        print(f"Urgência atual: {ocorrencia.urgencia} | Status Equipe: {ocorrencia.status_equipe}")
        print("\n1. Elevar Urgência para CRÍTICO\n2. Reduzir Urgência para Baixa\n3. Acionar Equipe de Campo\n4. Marcar como Resolvido\n5. Voltar")
        opcao = input("Opção: ").strip()

        actions = {"1": ocorrencia.elevar_urgencia, "2": ocorrencia.reduzir_urgencia, "3": ocorrencia.acionar_equipe, "4": ocorrencia.marcar_resolvido}
        if opcao in actions:
            print(actions[opcao]())
        elif opcao != "5":
            print("[ERRO] Opção inválida.")

    def exibir_relatorio_oficial(self):
        print("\n" + "=" * 50 + "\n       ALERTA OFICIAL - SALA DE SITUAÇÃO       \n" + "=" * 50)
        ocorrencias = self._listar_ocorrencias()
        if not ocorrencias:
            print("Nenhuma ocorrência registada no momento.\n" + "=" * 50)
            return
        for ocorrencia in ocorrencias:
            print(f"\n{ocorrencia}\n" + "-" * 50)

    def filtrar_ocorrencias(self):
        print("\n--- FILTRAR OCORRÊNCIAS ---\n1. Filtrar por Bairro / Região\n2. Filtrar por Nível de Urgência")
        escolha = input("Escolha o filtro (1-2): ").strip()
        todas = self._listar_ocorrencias()

        if escolha == "1":
            termo = input("Digite o nome do bairro/região: ").strip().lower()
            resultados = [o for o in todas if termo in o.bairro.lower()]
        elif escolha == "2":
            urgencia_alvo = input("Digite o nível de urgência (Alta, Média, Baixa, Crítico): ").strip().capitalize()
            resultados = [o for o in todas if o.urgencia.capitalize() == urgencia_alvo]
        else:
            print("[ERRO] Opção inválida.")
            return

        print("\n" + "=" * 50 + f"\n       RESULTADOS DO FILTRO ({len(resultados)} encontrados)       \n" + "=" * 50)
        if not resultados:
            print("Nenhuma ocorrência encontrada com estes critérios.")
        else:
            print("\n".join([str(o) + "\n" + "-" * 50 for o in resultados]))

    def gerenciar_chat_interno(self, usuario):
        while True:
            print("\n" + "=" * 65 + "\n        CANAL DE COMUNICAÇÃO (ADMIN ⇄ PREFEITURA)        \n" + "=" * 65)
            conexao = conectar_banco()
            cursor = conexao.cursor()
            cursor.execute("SELECT id, nome_remetente, cargo_remetente, mensagem, horario FROM chat_interno ORDER BY id ASC")
            mensagens = cursor.fetchall()
            conexao.close()

            if not mensagens:
                print("Nenhuma mensagem trocada no canal ainda.")
            else:
                for msg in mensagens:
                    print(f"[{msg[4]}] {msg[1]} ({msg[2]}):\n   -> {msg[3]}\n" + "-" * 65)

            print("\n1. Enviar nova mensagem\n2. Atualizar chat\n3. Voltar")
            opcao = input("Escolha uma opção (1-3): ").strip()

            if opcao == "1":
                texto = input("\nDigite sua mensagem: ").strip()
                if texto:
                    horario = datetime.datetime.now().strftime("%H:%M:%S - %d/%m/%Y")
                    cargo = "Super Admin" if usuario[3] == "super_admin" else ("Admin" if usuario[3] == "admin" else "Prefeitura")
                    conexao = conectar_banco()
                    cursor = conexao.cursor()
                    cursor.execute("INSERT INTO chat_interno (nome_remetente, cargo_remetente, mensagem, horario) VALUES (?, ?, ?, ?)", (usuario[1], cargo, texto, horario))
                    conexao.commit()
                    conexao.close()
                    print("\n[SUCESSO] Mensagem enviada!")
                else:
                    print("[ERRO] A mensagem não pode estar vazia.")
            elif opcao == "3":
                break

sistema = SistemaSalaSituacao()

def _data_valida(texto):
    if len(texto) == 10 and texto[2] == "/" and texto[5] == "/":
        partes = texto.split("/")
        if partes[0].isdigit() and partes[1].isdigit() and partes[2].isdigit():
            dia, mes, ano = int(partes[0]), int(partes[1]), int(partes[2])
            return 1900 <= ano <= 2026 and 1 <= mes <= 12 and 1 <= dia <= 31
    return False

def fluxo_editar_perfil(usuario):
    while True:
        print("\n" + "=" * 10 + " EDITAR PERFIL " + "=" * 10)
        print(f"1. Nome Completo: {usuario[1]}\n2. E-mail: {usuario[4]}\n3. Data de Nascimento: {usuario[7]}\n4. Bairro: {usuario[5]}\n5. Gênero: {usuario[6]}\n6. Alterar Senha\n7. Voltar")
        escolha = input("Escolha (1-7): ").strip()

        novo_nome, nova_data, novo_bairro, novo_genero = usuario[1], usuario[7], usuario[5], usuario[6]

        if escolha == "1":
            valor = input("Novo nome completo: ").strip()
            if not valor or valor.isdigit(): print("[ERRO] Inválido."); continue
            novo_nome = valor
        elif escolha == "2":
            senha_atual = input("Senha atual: ").strip()
            novo_email = input("Novo e-mail: ").strip()
            if novo_email != input("Confirme o novo e-mail: ").strip(): print("[ERRO] Não coincidem."); continue
            res = AlterarEmail(usuario[0], senha_atual, novo_email)
            if res: usuario = res
            continue
        elif escolha == "3":
            valor = input("Nova data (dd/mm/aaaa): ").strip()
            if not _data_valida(valor): print("[ERRO] Data inválida."); continue
            nova_data = valor
        elif escolha == "4":
            valor = input("Novo bairro: ").strip()
            if not valor: print("[ERRO] Inválido."); continue
            novo_bairro = valor
        elif escolha == "5":
            gen_op = input("Gênero (1. Feminino | 2. Masculino | 3. Outro): ").strip()
            novo_genero = "Feminino" if gen_op == "1" else ("Masculino" if gen_op == "2" else "Outro/prefiro não informar")
        elif escolha == "6":
            if AlterarSenha(usuario[0], input("Senha atual: ").strip(), input("Nova senha: ").strip()):
                print("\n[SUCESSO] Senha alterada!")
            else: print("[ERRO] Incorreta.")
            continue
        elif escolha == "7":
            return usuario
        else:
            print("[ERRO] Opção inválida."); continue

        atualizado = AtualizarDadosPerfil(usuario[0], novo_nome, novo_bairro, novo_genero, nova_data)
        if atualizado: usuario = atualizado

def menu_cidadao(usuario_atual):
    while True:
        print("\n" + "=" * 10 + " MENU DO CIDADÃO - BOCA DE LOBO " + "=" * 10)
        print("1. Mapa da Cidade / Radar\n2. Reportar Problema\n3. Ecoestações\n4. Índices de Chuvas\n5. Abrigos\n6. Suporte\n7. Meus Relatos\n8. Editar Perfil\n9. Sair")
        op = input("Escolha (1-9): ").strip()
        if op == "1": sistema.exibir_informacoes_gerais("Mapa", "Radar ativo e monitoramento de bueiros.")
        elif op == "2": sistema.reportar_problema(usuario_atual)
        elif op == "3": sistema.exibir_informacoes_gerais("Ecoestações", "Locais de descarte correto.")
        elif op == "4": sistema.exibir_informacoes_gerais("Chuvas", "Previsão pluviométrica em tempo real.")
        elif op == "5": sistema.exibir_informacoes_gerais("Abrigos", "Pontos de apoio em caso de enchentes.")
        elif op == "6": sistema.exibir_informacoes_gerais("Suporte", "Defesa Civil: 199")
        elif op == "7": sistema.ver_meus_relatos(usuario_atual[4])
        elif op == "8": usuario_atual = fluxo_editar_perfil(usuario_atual)
        elif op == "9": break

# Loop Principal
if __name__ == "__main__":
    while True:
        usuario_atual = None
        print("\n" + "=" * 35 + "\n   BOCA DE LOBO - PROJETO URBANO\n   Sua rua merece estar limpa!\n" + "=" * 35)
        print("1. Entrar\n2. Cadastrar\n3. Sair")
        opcao = input("\nEscolha (1-3): ").strip()

        if opcao == "2":
            print("\n--- CADASTRO ---")
            nome_completo = input("Nome Completo: ").strip()
            email = input("E-mail: ").strip()
            print("\nRequisitos da Senha: 8+ caracteres, com maiúscula, minúscula e número.")
            senha = input("Defina uma senha: ").strip()
            if senha != input("Confirme sua senha: ").strip() or not (any(c.isupper() for c in senha) and any(c.islower() for c in senha) and any(c.isdigit() for c in senha) and len(senha) >= 8):
                print("[ERRO] Senha fraca ou não confere.")
                continue
            bairro = input("Bairro: ").strip()
            genero = "Feminino" if input("Gênero (1. Fem | 2. Masc | 3. Outro): ") == "1" else "Masculino"
            data_nascimento = input("Data Nascimento (dd/mm/aaaa): ").strip()
            if not _data_valida(data_nascimento): print("[ERRO] Data inválida."); continue

            usuario_atual = SalvarUsuario(nome_completo, email, senha, bairro, genero, data_nascimento)

        elif opcao == "1":
            email = input("Email: ").strip()
            senha = input("Senha: ").strip()
            usuario_atual = FazerLogin(email, senha)

        elif opcao == "3":
            print("Até mais!")
            break

        if usuario_atual:
            role = usuario_atual[3]
            if role == "super_admin":
                while True:
                    print("\n" + "=" * 10 + " PAINEL SUPER ADMIN " + "=" * 10)
                    print("1. Registrar Ocorrência\n2. Atualizar Ocorrência\n3. Ver Alerta Oficial\n4. Filtrar Ocorrências\n5. Ver Usuários\n6. Promover a Super Admin\n7. Promover a Admin\n8. Promover a Prefeitura\n9. Rebaixar a Cidadão\n10. Excluir Usuário\n11. Chat Interno\n12. Editar Perfil\n13. Deslogar")
                    op = input("Escolha (1-13): ").strip()
                    if op == "1": sistema.registrar_chamado(usuario_atual)
                    elif op == "2": sistema.atualizar_ocorrencia()
                    elif op == "3": sistema.exibir_relatorio_oficial()
                    elif op_admin := op == "4": sistema.filtrar_ocorrencias() # Corrigido abaixo
                    elif op == "4": sistema.filtrar_ocorrencias()
                    elif op == "5": ListarUsuarios()
                    elif op == "6":
                        if ListarUsuarios(): TornarSuperAdmin(int(input("ID: ").strip()))
                    elif op == "7":
                        if ListarUsuarios(): TornarAdmin(int(input("ID: ").strip()))
                    elif op == "8":
                        if ListarUsuarios(): TornarPrefeitura(int(input("ID: ").strip()))
                    elif op == "9":
                        if ListarUsuarios(): RebaixarParaCidadao(int(input("ID: ").strip()))
                    elif op == "10":
                        if ListarUsuarios(): ExcluirUsuario(int(input("ID: ").strip()))
                    elif op == "11": sistema.gerenciar_chat_interno(usuario_atual)
                    elif op == "12": usuario_atual = fluxo_editar_perfil(usuario_atual)
                    elif op == "13": break

            elif role == "admin":
                while True:
                    print("\n" + "=" * 10 + " PAINEL ADMIN " + "=" * 10)
                    print("1. Registrar Ocorrência\n2. Atualizar Ocorrência\n3. Ver Alerta Oficial\n4. Filtrar Ocorrências\n5. Ver Usuários\n6. Chat Interno\n7. Editar Perfil\n8. Deslogar")
                    op = input("Escolha (1-8): ").strip()
                    if op == "1": sistema.registrar_chamado(usuario_atual)
                    elif op == "2": sistema.atualizar_ocorrencia()
                    elif op == "3": sistema.exibir_relatorio_oficial()
                    elif op == "4": sistema.filtrar_ocorrencias()
                    elif op == "5": ListarUsuarios()
                    elif op == "6": sistema.gerenciar_chat_interno(usuario_atual)
                    elif op == "7": usuario_atual = fluxo_editar_perfil(usuario_atual)
                    elif op == "8": break

            elif role == "prefeitura":
                while True:
                    print("\n" + "=" * 10 + " PAINEL PREFEITURA " + "=" * 10)
                    print("1. Registrar Ocorrência\n2. Atualizar Ocorrência\n3. Ver Alerta Oficial\n4. Filtrar Ocorrências\n5. Chat Interno\n6. Editar Perfil\n7. Deslogar")
                    op = input("Escolha (1-7): ").strip()
                    if op == "1": sistema.registrar_chamado(usuario_atual)
                    elif op == "2": sistema.atualizar_ocorrencia()
                    elif op == "3": sistema.exibir_relatorio_oficial()
                    elif op == "4": sistema.filtrar_ocorrencias()
                    elif op == "5": sistema.gerenciar_chat_interno(usuario_atual)
                    elif op == "6": usuario_atual = fluxo_editar_perfil(usuario_atual)
                    elif op == "7": break
            else:
                menu_cidadao(usuario_atual)
