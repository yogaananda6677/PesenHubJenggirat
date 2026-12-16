package com.pesenhub.jenggirat

import android.annotation.SuppressLint
import android.content.Intent
import android.graphics.Bitmap
import android.os.Bundle
import android.view.KeyEvent
import android.view.View
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import com.google.firebase.auth.FirebaseAuth
import com.pesenhub.jenggirat.databinding.ActivityCustomerHomeBinding

/**
 * Portal Pelanggan (Tanpa Login) sebagai halaman utama PesenHub Jenggirat.
 * Langsung memuat WebView pemesanan Laravel (Modul 10 PML), serta akses cepat ke
 * Gemini AI Best Seller, Peta & Rute OSMdroid, dan Portal Kasir (Login Firebase Auth).
 */
class CustomerHomeActivity : AppCompatActivity(), View.OnClickListener {

    lateinit var b: ActivityCustomerHomeBinding
    lateinit var wbSet: WebSettings

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        b = ActivityCustomerHomeBinding.inflate(layoutInflater)
        setContentView(b.root)

        ViewCompat.setOnApplyWindowInsetsListener(b.main) { v, insets ->
            val systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars())
            v.setPadding(systemBars.left, systemBars.top, systemBars.right, systemBars.bottom)
            insets
        }

        listOf(
            b.btnPortalKasir,
            b.btnAiBestSeller,
            b.btnLokasiOutlet
        ).forEach { it.setOnClickListener(this) }

        setupWebView()
        b.webCustomer.loadUrl(MenuApiHelper.getBaseUrl(this))
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun setupWebView() {
        wbSet = b.webCustomer.settings
        wbSet.domStorageEnabled = true
        wbSet.displayZoomControls = false
        wbSet.useWideViewPort = true
        wbSet.javaScriptEnabled = true
        wbSet.cacheMode = WebSettings.LOAD_DEFAULT
        wbSet.setGeolocationEnabled(true)
        wbSet.allowFileAccess = true
        wbSet.allowContentAccess = true
        wbSet.loadsImagesAutomatically = true

        b.webCustomer.webViewClient = object : WebViewClient() {
            override fun onPageStarted(view: WebView?, url: String?, favicon: Bitmap?) {
                b.pbCustomerWeb.visibility = View.VISIBLE
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                b.pbCustomerWeb.visibility = View.GONE
            }
        }
    }

    override fun onClick(v: View?) {
        when (v?.id) {
            R.id.btnPortalKasir -> {
                val user = FirebaseAuth.getInstance().currentUser
                if (user != null && user.isEmailVerified) {
                    startActivity(Intent(this, MainActivity::class.java))
                } else {
                    startActivity(Intent(this, LoginActivity::class.java))
                }
            }
            R.id.btnAiBestSeller -> {
                startActivity(Intent(this, GeminiAssistantActivity::class.java))
            }
            R.id.btnLokasiOutlet -> {
                startActivity(Intent(this, MapsActivity::class.java))
            }
        }
    }

    override fun onKeyDown(keyCode: Int, event: KeyEvent?): Boolean {
        if (keyCode == KeyEvent.KEYCODE_BACK && b.webCustomer.canGoBack()) {
            b.webCustomer.goBack()
            return true
        }
        return super.onKeyDown(keyCode, event)
    }
}
