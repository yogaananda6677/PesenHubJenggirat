package com.pesenhub.jenggirat

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.google.ai.client.generativeai.GenerativeModel
import com.google.ai.client.generativeai.type.content
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

/**
 * ViewModel Chatbot & Rekomendasi Menu Best Seller dengan Gemini AI (Modul 15 PML).
 */
class ChatViewModel : ViewModel() {

    private var chatSession: com.google.ai.client.generativeai.Chat? = null
    private val _message = MutableStateFlow<List<Chat>>(emptyList())
    val message: StateFlow<List<Chat>> = _message

    private var catalogContext: String = ""

    fun setCatalogContext(summary: String) {
        catalogContext = summary
    }

    private fun getOrCreateChatSession(): com.google.ai.client.generativeai.Chat {
        chatSession?.let { return it }
        val genModel = GenerativeModel(
            modelName = "gemini-3.5-flash-lite",
            apiKey = BuildConfig.GEMINI_AI_KEY,
            systemInstruction = content {
                text(
                    "Kamu adalah asisten kuliner ramah untuk outlet Martabak & Terang Bulan PesenHub Jenggirat di Kediri. " +
                        "Bantu pelanggan memilih menu best seller, kombinasi topping, dan estimasi porsi dengan jawaban ringkas, jelas, dan menggugah selera."
                )
            }
        )
        return genModel.startChat().also { chatSession = it }
    }

    fun sendMessage(prompt: String) {
        val cleanPrompt = prompt.trim()
        if (cleanPrompt.isEmpty()) return

        val userChat = Chat(cleanPrompt, ChatRole.USER)
        _message.value = _message.value + userChat

        if (BuildConfig.GEMINI_AI_KEY.isBlank()) {
            _message.value = _message.value + Chat(
                "API Key Gemini belum dikonfigurasi. Tambahkan `GEMINI_AI_KEY=...` di file `local.properties` lalu rebuild aplikasi.",
                ChatRole.MODEL_AI
            )
            return
        }

        val finalPrompt = if (catalogContext.isNotBlank() && _message.value.size == 1) {
            "Berikut daftar menu aktif dari MySQL:\n$catalogContext\n\nPertanyaan pelanggan: $cleanPrompt"
        } else {
            cleanPrompt
        }

        viewModelScope.launch {
            try {
                val session = getOrCreateChatSession()
                val response = session.sendMessage(finalPrompt)
                val text = response.text ?: "Maaf, saya belum bisa menjawab saat ini."
                _message.value = _message.value + Chat(text, ChatRole.MODEL_AI)
            } catch (t: Throwable) {
                _message.value = _message.value + Chat(
                    "Kendala koneksi Gemini AI: ${t.localizedMessage ?: "Coba beberapa saat lagi"}",
                    ChatRole.MODEL_AI
                )
            }
        }
    }
}
