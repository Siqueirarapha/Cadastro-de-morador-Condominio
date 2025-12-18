# Servidor Flask para a Aplicação do Condomínio
from flask import Flask, request, render_template, redirect, url_for
import mysql.connector

# --- Configurações do Flask e do MySQL ---
app = Flask(__name__)

# Configurações do Banco de Dados MySQL
# ATENÇÃO: O usuário deve ser 'root' para o Flask conseguir se conectar.
DB_CONFIG = {
    'host': 'localhost',        
    'user': 'root',             # CORRIGIDO: Usar 'root'
    'password': 'Gabriel123@',  # Sua senha
    'database': 'condominio_db' 
}

def get_db_connection():
    """Função para estabelecer a conexão com o banco de dados."""
    return mysql.connector.connect(**DB_CONFIG)

# --- Rotas do Servidor ---

@app.route('/')
def index():
    """Rota principal que renderiza o formulário (cadastro.html)."""
    return render_template('cadastro.html') 

@app.route('/submit', methods=['POST'])
def submit_cadastro():
    """Rota que processa o envio do formulário e insere os dados."""
    if request.method == 'POST':
        # 1. Capturar os dados do formulário
        nome = request.form['nome']
        cpf = request.form['cpf']
        data_nascimento = request.form['data_nascimento']
        telefone = request.form['telefone']
        email = request.form['email']
        bloco = request.form['bloco']
        apartamento = request.form['apartamento']

        conn = None
        cursor = None
        try:
            # 2. Conectar ao MySQL
            conn = get_db_connection()
            cursor = conn.cursor()

            # 3. Query SQL para inserção de dados
            query = """
                INSERT INTO moradores 
                (nome, cpf, data_nascimento, telefone, email, bloco, apartamento) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            data = (nome, cpf, data_nascimento, telefone, email, bloco, apartamento)

            # 4. Executar a query e commitar
            cursor.execute(query, data)
            conn.commit()
            
            return "✅ Cadastro realizado com sucesso! <br><a href='/'>Voltar</a> | <a href='/moradores'>Ver Lista</a>"

        except mysql.connector.Error as err:
            # Em caso de erro 
            print(f"Erro ao cadastrar no banco de dados: {err}")
            return f"❌ Erro ao cadastrar. Detalhes do erro: {err}", 500
            
        finally:
            # 5. Fechar a conexão
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()
                
@app.route('/moradores')
def listar_moradores():
    """Rota para buscar e exibir a lista de todos os moradores."""
    moradores = []
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # SQL para buscar TODOS os dados (9 colunas, incluindo data_cadastro)
        query = "SELECT id, nome, cpf, data_nascimento, telefone, email, bloco, apartamento, data_cadastro FROM moradores"
        cursor.execute(query)
        
        # Pega todos os resultados
        moradores = cursor.fetchall()

    except mysql.connector.Error as err:
        print(f"Erro ao buscar moradores: {err}")
        return f"❌ Erro ao listar moradores: {err}", 500
        
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
            
    # Renderiza a nova página HTML, passando a lista de moradores
    return render_template('lista_moradores.html', moradores=moradores)


if __name__ == '__main__':
    # Execute o Flask. Certifique-se que o MySQL Server está rodando.
    app.run(debug=True)