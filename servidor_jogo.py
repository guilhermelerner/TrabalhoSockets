# servidor_jogo.py
import socket
import threading
import random

# --- Configuração do Servidor ---
HOST = '127.0.0.1'  # Endereço para rodar localmente (localhost)
PORT = 65432        # Porta para escutar

# Gera o número secreto que os jogadores devem adivinhar
numero_secreto = random.randint(1, 100)
print(f"O número secreto é: {numero_secreto}")

# Cria e configura o socket do servidor
# SOCK_STREAM indica que estamos usando o protocolo TCP
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT)) # Corresponde à chamada 'bind' da API 
server_socket.listen()           # Corresponde à chamada 'listen' da API 

print(f"[*] Servidor do jogo escutando em {HOST}:{PORT}")

# Lista para guardar a conexão de todos os clientes (jogadores)
clients = []
vencedor_encontrado = threading.Event() # Evento para sinalizar quando o jogo acabou

def broadcast(message):
    """Envia uma mensagem para todos os clientes conectados."""
    for client_conn in clients:
        try:
            client_conn.send(message)
        except:
            clients.remove(client_conn) # Remove se houver erro na conexão

def handle_client(conn, addr):
    """Função para gerenciar a comunicação com cada jogador."""
    clients.append(conn)
    print(f"[*] Novo jogador conectado de {addr}")
    conn.send(b"Bem-vindo ao jogo 'Adivinhe o Numero' (1-100)!\nDigite seu palpite: ")

    while not vencedor_encontrado.is_set():
        try:
            # Recebe dados do cliente (chamada 'read'/'recv') 
            data = conn.recv(1024).decode('utf-8').strip()
            if not data:
                break

            palpite = int(data)

            if palpite < numero_secreto:
                conn.send(b"Maior! Tente de novo: ")
            elif palpite > numero_secreto:
                conn.send(b"Menor! Tente de novo: ")
            else:
                # Se acertou, define o evento para parar outros jogadores
                vencedor_encontrado.set()
                mensagem_vitoria = f"O jogador de {addr} acertou! O numero era {numero_secreto}.".encode('utf-8')
                print(mensagem_vitoria.decode('utf-8'))
                broadcast(b"\nFIM DE JOGO!\n" + mensagem_vitoria)
                break
        except (ValueError, ConnectionResetError):
            # Se o jogador enviar algo que não é um número ou desconectar
            break

    # Fecha a conexão com este cliente
    clients.remove(conn)
    conn.close() # Corresponde à chamada 'close' 
    print(f"[*] Jogador {addr} desconectado.")

# Loop principal para aceitar novas conexões de jogadores
while not vencedor_encontrado.is_set():
    try:
        # Bloqueia e espera por uma nova conexão [
        conn, addr = server_socket.accept() # Corresponde à chamada 'accept' 
        
        # Cria uma nova thread para o jogador. Recomendado para evitar bloqueio 
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()
    except OSError:
        # Ocorre quando o socket do servidor é fechado enquanto em accept()
        break

print("[*] Jogo terminado. Servidor desligando.")
server_socket.close()