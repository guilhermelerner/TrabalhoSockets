# cliente_jogo.py
import socket

HOST = '127.0.0.1'
PORT = 65432

# Cria o socket do cliente
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    # Tenta estabelecer conexão com o servidor
    client_socket.connect((HOST, PORT)) # Corresponde à chamada 'connect' 
except ConnectionRefusedError:
    print("[ERRO] O servidor do jogo parece estar offline.")
    exit()

# Loop para receber mensagens do servidor
while True:
    try:
        # Recebe dados do servidor ('read'/'recv') 
        resposta = client_socket.recv(1024).decode('utf-8')
        print(resposta, end='')

        if "FIM DE JOGO" in resposta:
            break

        if not resposta:
            print("\nO servidor encerrou a conexao.")
            break
        
        # Envia dados para o servidor ('write'/'send') 
        palpite = input()
        client_socket.send(palpite.encode('utf-8'))

    except (ConnectionAbortedError, ConnectionResetError):
        print("\nConexao com o servidor foi perdida.")
        break

# Fecha o socket ao final 
client_socket.close()