package com.pesenhub.jenggirat

enum class ChatRole {
    USER,
    MODEL_AI
}

data class Chat(
    val message: String,
    val role: ChatRole,
    val timeStamp: Long = System.currentTimeMillis()
)
