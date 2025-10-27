"""
Script simples para testar se o WebSocket está retornando áudio processado
"""

import asyncio
import websockets
import json
import base64
import time

async def test_websocket():
    uri = "ws://localhost:5000/api/v1/streaming/ws/audio-streaming"
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ Conectado ao WebSocket")
            
            # Aguarda mensagem de boas-vindas
            welcome = await websocket.recv()
            print(f"📨 Boas-vindas: {welcome}")
            
            # Inicia sessão
            session_id = "test-session-123"
            start_message = {
                "type": "start_session",
                "session_id": session_id
            }
            
            await websocket.send(json.dumps(start_message))
            print(f"🎯 Sessão iniciada: {session_id}")
            
            # Aguarda confirmação
            response = await websocket.recv()
            print(f"📨 Resposta: {response}")
            
            # Cria áudio fake (silêncio) para teste
            fake_audio = b'\x00' * 44100 * 2 * 5  # 5 segundos de silêncio, 16-bit mono
            audio_b64 = base64.b64encode(fake_audio).decode('utf-8')
            
            # Envia chunk de teste
            chunk_message = {
                "type": "audio_chunk",
                "session_id": session_id,
                "chunk_id": "test_chunk_1",
                "audio_data": audio_b64,
                "is_final": False
            }
            
            await websocket.send(json.dumps(chunk_message))
            print(f"📤 Chunk enviado: {len(fake_audio)} bytes")
            
            # Aguarda processamento
            print("⏳ Aguardando resposta do servidor...")
            
            try:
                # Aguarda até 30 segundos por uma resposta
                response = await asyncio.wait_for(websocket.recv(), timeout=30.0)
                data = json.loads(response)
                
                print(f"📨 Resposta recebida:")
                print(f"   Tipo: {data.get('type')}")
                print(f"   Status: {data.get('status')}")
                print(f"   Mensagem: {data.get('message')}")
                
                if data.get('processed_audio_data'):
                    processed_size = len(data.get('processed_audio_data'))
                    print(f"   Áudio processado: {processed_size} chars (base64)")
                    print("✅ SUCESSO: Servidor retornou áudio processado!")
                else:
                    print("❌ PROBLEMA: Servidor não retornou áudio processado")
                    
            except asyncio.TimeoutError:
                print("⏰ TIMEOUT: Servidor não respondeu em 30 segundos")
            
            # Encerra sessão
            stop_message = {
                "type": "stop_session",
                "session_id": session_id
            }
            await websocket.send(json.dumps(stop_message))
            print("🛑 Sessão encerrada")
            
    except Exception as e:
        print(f"❌ Erro: {str(e)}")

if __name__ == "__main__":
    print("🧪 Testando processamento WebSocket...")
    asyncio.run(test_websocket())