package com.pesenhub.jenggirat

import android.content.Context
import android.os.Bundle
import android.view.View
import android.view.inputmethod.InputMethodManager
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.lifecycle.lifecycleScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.pesenhub.jenggirat.databinding.ActivityGeminiAssistantBinding
import io.noties.markwon.Markwon
import kotlinx.coroutines.launch

/**
 * Halaman Asisten AI & Best Seller PesenHub Jenggirat (Modul 15 PML - Gemini AI).
 * Menggunakan ViewModel, StateFlow, Markwon, dan konteks katalog dari Laravel MySQL.
 */
class GeminiAssistantActivity : AppCompatActivity() {

    private var _b: ActivityGeminiAssistantBinding? = null
    private val b get() = _b!!

    private lateinit var md: Markwon
    private val viewModel: ChatViewModel by viewModels {
        viewModelFactory {
            initializer { ChatViewModel() }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        _b = ActivityGeminiAssistantBinding.inflate(layoutInflater)
        setContentView(b.root)

        ViewCompat.setOnApplyWindowInsetsListener(b.main) { v, insets ->
            val systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars())
            v.setPadding(systemBars.left, systemBars.top, systemBars.right, systemBars.bottom)
            insets
        }

        b.toolbarAi.setNavigationOnClickListener { finish() }
        md = Markwon.create(this)

        // Muat ringkasan menu MySQL untuk konteks rekomendasi AI
        lifecycleScope.launch {
            try {
                val menus = MenuApiHelper.fetchMenus(this@GeminiAssistantActivity, onlyAvailable = true)
                if (menus.isNotEmpty()) {
                    val summary = menus.take(15).joinToString("\n") {
                        "- ${it.name} (${it.category}): Rp ${it.priceForChannel("CUSTOMER_WEB")}"
                    }
                    viewModel.setCatalogContext(summary)
                }
            } catch (_: Exception) {
                // Abaikan jika offline
            }
        }

        b.btnKirimPertanyaan.setOnClickListener {
            val prompt = b.edPertanyaan.text.toString()
            if (prompt.isNotBlank()) {
                viewModel.sendMessage(prompt)
                b.edPertanyaan.setText("")
                val imm = getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager
                val view = currentFocus ?: View(this)
                imm.hideSoftInputFromWindow(view.windowToken, 0)
            }
        }

        b.btnQuickBestSeller.setOnClickListener {
            viewModel.sendMessage("Rekomendasikan 3 menu best seller Martabak & Terang Bulan untuk 3-4 orang beserta alasannya.")
        }

        lifecycleScope.launch {
            viewModel.message.collect { chatList ->
                if (chatList.isEmpty()) return@collect
                val fullConversation = StringBuilder()
                chatList.forEach { chat ->
                    val sender = if (chat.role == ChatRole.USER) "**Pertanyaan :**" else "**Jawaban AI :**"
                    fullConversation.append("$sender\n${chat.message}\n\n---\n\n")
                }
                md.setMarkdown(b.txResponse, fullConversation.toString())
                b.scView.post { b.scView.fullScroll(View.FOCUS_DOWN) }
            }
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        _b = null
    }
}
