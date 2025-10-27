/**
 * Exemplo de implementação de streaming de áudio em tempo real
 * para aplicativo Android em Kotlin
 * 
 * Este exemplo demonstra como:
 * 1. Iniciar uma sessão de streaming
 * 2. Conectar via WebSocket
 * 3. Capturar áudio do microfone
 * 4. Enviar chunks de áudio
 * 5. Receber feedback em tempo real
 * 6. Finalizar o streaming
 */

import android.Manifest
import android.content.pm.PackageManager
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import android.os.Bundle
import android.util.Log
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import kotlinx.coroutines.*
import okhttp3.*
import okio.ByteString
import org.json.JSONObject
import java.util.*
import java.util.concurrent.TimeUnit
import android.util.Base64

class AudioStreamingActivity : AppCompatActivity() {
    
    companion object {
        private const val TAG = "AudioStreaming"
        private const val PERMISSION_REQUEST_CODE = 123
        private const val API_BASE_URL = "http://localhost:5000"
        
        // Configurações de áudio
        private const val SAMPLE_RATE = 44100
        private const val CHANNEL_CONFIG = AudioFormat.CHANNEL_IN_MONO
        private const val AUDIO_FORMAT = AudioFormat.ENCODING_PCM_16BIT
        private const val CHUNK_SIZE = 4096 // 4KB por chunk
    }
    
    // Autenticação
    private var authToken: String? = null
    private var currentUser: UserInfo? = null
    
    // Componentes de UI (implementar conforme necessário)
    private lateinit var startButton: android.widget.Button
    private lateinit var stopButton: android.widget.Button
    private lateinit var statusTextView: android.widget.TextView
    private lateinit var progressBar: android.widget.ProgressBar
    
    // WebSocket e streaming
    private var webSocket: WebSocket? = null
    private var audioRecord: AudioRecord? = null
    private var sessionId: String? = null
    private var isRecording = false
    private var chunkIndex = 0
    
    // Coroutines
    private val streamingScope = CoroutineScope(Dispatchers.IO + SupervisorJob())
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_audio_streaming)
        
        // Inicializar componentes de UI
        initializeViews()
        
        // Verificar permissões
        checkPermissions()
    }
    
    private fun initializeViews() {
        // Implementar binding dos componentes de UI
        // startButton = findViewById(R.id.startButton)
        // stopButton = findViewById(R.id.stopButton)
        // statusTextView = findViewById(R.id.statusTextView)
        // progressBar = findViewById(R.id.progressBar)
        
        // Configurar listeners
        startButton.setOnClickListener { startStreaming() }
        stopButton.setOnClickListener { stopStreaming() }
    }
    
    private fun checkPermissions() {
        if (ContextCompat.checkSelfPermission(
                this,
                Manifest.permission.RECORD_AUDIO
            ) != PackageManager.PERMISSION_GRANTED
        ) {
            ActivityCompat.requestPermissions(
                this,
                arrayOf(Manifest.permission.RECORD_AUDIO),
                PERMISSION_REQUEST_CODE
            )
        }
    }
    
    /**
     * Faz login do usuário
     */
    private suspend fun login(email: String, password: String): UserInfo = withContext(Dispatchers.IO) {
        val client = OkHttpClient()
        
        val requestBody = JSONObject().apply {
            put("email", email)
            put("password", password)
        }.toString()
        
        val request = Request.Builder()
            .url("$API_BASE_URL/auth/login")
            .post(RequestBody.create(MediaType.get("application/json"), requestBody))
            .build()
        
        val response = client.newCall(request).execute()
        
        if (!response.isSuccessful) {
            throw Exception("Erro no login: ${response.code}")
        }
        
        val responseBody = response.body?.string()
        val json = JSONObject(responseBody)
        
        val token = json.getString("token")
        val userJson = json.getJSONObject("user")
        
        authToken = token
        currentUser = UserInfo(
            id = userJson.getString("id"),
            name = userJson.getString("name"),
            email = userJson.getString("email")
        )
        
        Log.d(TAG, "Login realizado com sucesso para: ${currentUser?.email}")
        
        return@withContext currentUser!!
    }
    
    /**
     * Inicia o processo de streaming
     */
    private fun startStreaming() {
        if (isRecording) return
        
        streamingScope.launch {
            try {
                updateStatus("Iniciando sessão de streaming...")
                
                // 1. Criar sessão de streaming
                val session = createStreamingSession()
                sessionId = session.sessionId
                
                updateStatus("Sessão criada: ${session.sessionId}")
                
                // 2. Conectar WebSocket
                connectWebSocket(session.sessionId)
                
                // 3. Iniciar gravação de áudio
                startAudioRecording()
                
                updateStatus("Streaming iniciado com sucesso!")
                
            } catch (e: Exception) {
                Log.e(TAG, "Erro ao iniciar streaming", e)
                updateStatus("Erro: ${e.message}")
            }
        }
    }
    
    /**
     * Para o streaming
     */
    private fun stopStreaming() {
        if (!isRecording) return
        
        streamingScope.launch {
            try {
                updateStatus("Finalizando streaming...")
                
                // 1. Parar gravação
                stopAudioRecording()
                
                // 2. Finalizar streaming via WebSocket
                endStreaming()
                
                // 3. Fechar WebSocket
                closeWebSocket()
                
                updateStatus("Streaming finalizado!")
                
            } catch (e: Exception) {
                Log.e(TAG, "Erro ao parar streaming", e)
                updateStatus("Erro: ${e.message}")
            }
        }
    }
    
    /**
     * Cria uma nova sessão de streaming via API REST
     */
    private suspend fun createStreamingSession(): StreamingSession = withContext(Dispatchers.IO) {
        if (authToken == null) {
            throw Exception("Usuário não autenticado")
        }
        
        val client = OkHttpClient.Builder()
            .connectTimeout(30, TimeUnit.SECONDS)
            .readTimeout(30, TimeUnit.SECONDS)
            .build()
        
        val requestBody = JSONObject().apply {
            put("user_id", currentUser?.id ?: "unknown")
        }.toString()
        
        val request = Request.Builder()
            .url("$API_BASE_URL/streaming/start-streaming")
            .addHeader("Authorization", "Bearer $authToken")
            .post(RequestBody.create(MediaType.get("application/json"), requestBody))
            .build()
        
        val response = client.newCall(request).execute()
        
        if (!response.isSuccessful) {
            throw Exception("Erro ao criar sessão: ${response.code}")
        }
        
        val responseBody = response.body?.string()
        val jsonResponse = JSONObject(responseBody)
        
        StreamingSession(
            sessionId = jsonResponse.getString("session_id"),
            status = jsonResponse.getString("status"),
            message = jsonResponse.getString("message")
        )
    }
    
    /**
     * Conecta ao WebSocket para streaming em tempo real
     */
    private fun connectWebSocket(sessionId: String) {
        if (authToken == null) {
            throw Exception("Usuário não autenticado")
        }
        
        val client = OkHttpClient.Builder()
            .connectTimeout(30, TimeUnit.SECONDS)
            .build()
        
        val request = Request.Builder()
            .url("$API_BASE_URL/streaming/ws/$sessionId?token=$authToken")
            .build()
        
        webSocket = client.newWebSocket(request, object : WebSocketListener() {
            override fun onOpen(webSocket: WebSocket, response: Response) {
                Log.d(TAG, "WebSocket conectado")
                updateStatus("WebSocket conectado")
            }
            
            override fun onMessage(webSocket: WebSocket, text: String) {
                handleWebSocketMessage(text)
            }
            
            override fun onMessage(webSocket: WebSocket, bytes: ByteString) {
                Log.d(TAG, "Mensagem binária recebida: ${bytes.size()} bytes")
            }
            
            override fun onClosing(webSocket: WebSocket, code: Int, reason: String) {
                Log.d(TAG, "WebSocket fechando: $code - $reason")
                updateStatus("WebSocket fechando")
            }
            
            override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
                Log.d(TAG, "WebSocket fechado: $code - $reason")
                updateStatus("WebSocket fechado")
            }
            
            override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
                Log.e(TAG, "Erro no WebSocket", t)
                updateStatus("Erro no WebSocket: ${t.message}")
            }
        })
    }
    
    /**
     * Processa mensagens recebidas do WebSocket
     */
    private fun handleWebSocketMessage(message: String) {
        try {
            val json = JSONObject(message)
            val type = json.getString("type")
            
            when (type) {
                "connection_established" -> {
                    Log.d(TAG, "Conexão estabelecida: ${json.getString("message")}")
                    updateStatus("Conexão estabelecida")
                }
                
                "chunk_received" -> {
                    val chunkIndex = json.getInt("chunk_index")
                    val chunksReceived = json.getInt("chunks_received")
                    val totalBytes = json.getLong("total_bytes")
                    val estimatedDuration = json.optDouble("estimated_duration", 0.0)
                    
                    Log.d(TAG, "Chunk $chunkIndex recebido. Total: $chunksReceived")
                    updateProgress(chunksReceived, totalBytes, estimatedDuration)
                }
                
                "streaming_completed" -> {
                    val audioPath = json.getString("audio_path")
                    val totalChunks = json.getInt("total_chunks")
                    val totalBytes = json.getLong("total_bytes")
                    
                    Log.d(TAG, "Streaming completado! Áudio salvo em: $audioPath")
                    updateStatus("Streaming completado! Total: $totalChunks chunks")
                    
                    // Aqui você pode implementar a reprodução do áudio final
                    // ou navegação para uma tela de resultado
                }
                
                "error" -> {
                    val errorMessage = json.getString("message")
                    Log.e(TAG, "Erro do servidor: $errorMessage")
                    updateStatus("Erro: $errorMessage")
                }
                
                "pong" -> {
                    Log.d(TAG, "Ping/Pong - conexão ativa")
                }
                
                else -> {
                    Log.w(TAG, "Tipo de mensagem desconhecido: $type")
                }
            }
            
        } catch (e: Exception) {
            Log.e(TAG, "Erro ao processar mensagem WebSocket", e)
        }
    }
    
    /**
     * Inicia a gravação de áudio do microfone
     */
    private fun startAudioRecording() {
        val bufferSize = AudioRecord.getMinBufferSize(
            SAMPLE_RATE,
            CHANNEL_CONFIG,
            AUDIO_FORMAT
        )
        
        if (bufferSize == AudioRecord.ERROR_BAD_VALUE) {
            throw Exception("Tamanho de buffer inválido")
        }
        
        audioRecord = AudioRecord(
            MediaRecorder.AudioSource.MIC,
            SAMPLE_RATE,
            CHANNEL_CONFIG,
            AUDIO_FORMAT,
            bufferSize
        )
        
        if (audioRecord?.state != AudioRecord.STATE_INITIALIZED) {
            throw Exception("Erro ao inicializar AudioRecord")
        }
        
        audioRecord?.startRecording()
        isRecording = true
        chunkIndex = 0
        
        // Iniciar thread de captura de áudio
        streamingScope.launch {
            captureAudioChunks()
        }
        
        Log.d(TAG, "Gravação de áudio iniciada")
    }
    
    /**
     * Captura chunks de áudio e envia via WebSocket
     */
    private suspend fun captureAudioChunks() {
        val buffer = ByteArray(CHUNK_SIZE)
        
        while (isRecording && audioRecord?.recordingState == AudioRecord.RECORDSTATE_RECORDING) {
            try {
                val bytesRead = audioRecord?.read(buffer, 0, CHUNK_SIZE) ?: 0
                
                if (bytesRead > 0) {
                    // Enviar chunk via WebSocket
                    sendAudioChunk(buffer.copyOf(bytesRead))
                    chunkIndex++
                    
                    // Pequena pausa para não sobrecarregar
                    delay(100) // 100ms entre chunks
                }
                
            } catch (e: Exception) {
                Log.e(TAG, "Erro ao capturar chunk de áudio", e)
                break
            }
        }
    }
    
    /**
     * Envia um chunk de áudio via WebSocket
     */
    private fun sendAudioChunk(audioData: ByteArray) {
        try {
            // Converter para Base64
            val base64Data = Base64.encodeToString(audioData, Base64.NO_WRAP)
            
            // Criar mensagem JSON
            val message = JSONObject().apply {
                put("type", "audio_chunk")
                put("session_id", sessionId)
                put("chunk_data", base64Data)
                put("chunk_index", chunkIndex)
                put("sample_rate", SAMPLE_RATE)
                put("channels", 1)
                put("bit_depth", 16)
                put("timestamp", System.currentTimeMillis())
            }.toString()
            
            // Enviar via WebSocket
            webSocket?.send(message)
            
            Log.d(TAG, "Chunk $chunkIndex enviado (${audioData.size} bytes)")
            
        } catch (e: Exception) {
            Log.e(TAG, "Erro ao enviar chunk de áudio", e)
        }
    }
    
    /**
     * Para a gravação de áudio
     */
    private fun stopAudioRecording() {
        isRecording = false
        
        audioRecord?.apply {
            stop()
            release()
        }
        audioRecord = null
        
        Log.d(TAG, "Gravação de áudio parada")
    }
    
    /**
     * Finaliza o streaming via WebSocket
     */
    private fun endStreaming() {
        try {
            val message = JSONObject().apply {
                put("type", "end_streaming")
                put("session_id", sessionId)
            }.toString()
            
            webSocket?.send(message)
            Log.d(TAG, "Comando de finalização enviado")
            
        } catch (e: Exception) {
            Log.e(TAG, "Erro ao finalizar streaming", e)
        }
    }
    
    /**
     * Fecha a conexão WebSocket
     */
    private fun closeWebSocket() {
        webSocket?.close(1000, "Finalização normal")
        webSocket = null
        Log.d(TAG, "WebSocket fechado")
    }
    
    /**
     * Atualiza o status na UI (executa na thread principal)
     */
    private fun updateStatus(message: String) {
        runOnUiThread {
            statusTextView.text = message
            Log.d(TAG, "Status: $message")
        }
    }
    
    /**
     * Atualiza o progresso na UI
     */
    private fun updateProgress(chunksReceived: Int, totalBytes: Long, estimatedDuration: Double) {
        runOnUiThread {
            // Atualizar progress bar ou outros indicadores
            progressBar.progress = (estimatedDuration * 10).toInt() // Exemplo
            statusTextView.text = "Chunks: $chunksReceived, Bytes: $totalBytes, Duração: ${String.format("%.1f", estimatedDuration)}s"
        }
    }
    
    /**
     * Obtém o status da sessão de streaming
     */
    private suspend fun getStreamingStatus(): StreamingStatus = withContext(Dispatchers.IO) {
        val client = OkHttpClient()
        val request = Request.Builder()
            .url("$API_BASE_URL/streaming/streaming-status/$sessionId")
            .build()
        
        val response = client.newCall(request).execute()
        
        if (!response.isSuccessful) {
            throw Exception("Erro ao obter status: ${response.code}")
        }
        
        val responseBody = response.body?.string()
        val json = JSONObject(responseBody)
        
        StreamingStatus(
            sessionId = json.getString("session_id"),
            status = json.getString("status"),
            chunksReceived = json.getInt("chunks_received"),
            totalBytes = json.getLong("total_bytes"),
            estimatedDuration = json.optDouble("estimated_duration", 0.0)
        )
    }
    
    /**
     * Cancela a sessão de streaming
     */
    private suspend fun cancelStreaming() = withContext(Dispatchers.IO) {
        val client = OkHttpClient()
        val request = Request.Builder()
            .url("$API_BASE_URL/streaming/cancel-streaming/$sessionId")
            .delete()
            .build()
        
        val response = client.newCall(request).execute()
        
        if (!response.isSuccessful) {
            throw Exception("Erro ao cancelar streaming: ${response.code}")
        }
        
        Log.d(TAG, "Streaming cancelado")
    }
    
    override fun onDestroy() {
        super.onDestroy()
        
        // Limpar recursos
        stopStreaming()
        streamingScope.cancel()
        
        Log.d(TAG, "Activity destruída")
    }
    
    // Data classes para representar as respostas da API
    data class UserInfo(
        val id: String,
        val name: String,
        val email: String
    )
    
    data class StreamingSession(
        val sessionId: String,
        val status: String,
        val message: String
    )
    
    data class StreamingStatus(
        val sessionId: String,
        val status: String,
        val chunksReceived: Int,
        val totalBytes: Long,
        val estimatedDuration: Double
    )
}

/**
 * Exemplo de uso em um Fragment ou outra Activity
 */
class StreamingFragment : androidx.fragment.app.Fragment() {
    
    private var streamingActivity: AudioStreamingActivity? = null
    
    override fun onAttach(context: android.content.Context) {
        super.onAttach(context)
        if (context is AudioStreamingActivity) {
            streamingActivity = context
        }
    }
    
    fun startStreaming() {
        streamingActivity?.startStreaming()
    }
    
    fun stopStreaming() {
        streamingActivity?.stopStreaming()
    }
}

/**
 * Exemplo de layout XML (activity_audio_streaming.xml)
 */
/*
<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:padding="16dp">

    <TextView
        android:id="@+id/statusTextView"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="Pronto para iniciar streaming"
        android:textSize="16sp"
        android:gravity="center"
        android:layout_marginBottom="16dp" />

    <ProgressBar
        android:id="@+id/progressBar"
        style="?android:attr/progressBarStyleHorizontal"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginBottom="16dp" />

    <Button
        android:id="@+id/startButton"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="Iniciar Streaming"
        android:layout_marginBottom="8dp" />

    <Button
        android:id="@+id/stopButton"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="Parar Streaming"
        android:enabled="false" />

</LinearLayout>
*/

/**
 * Dependências necessárias no build.gradle (app)
 */
/*
dependencies {
    // WebSocket
    implementation 'com.squareup.okhttp3:okhttp:4.9.3'
    
    // Coroutines
    implementation 'org.jetbrains.kotlinx:kotlinx-coroutines-android:1.6.4'
    
    // JSON
    implementation 'org.json:json:20210307'
}
*/
