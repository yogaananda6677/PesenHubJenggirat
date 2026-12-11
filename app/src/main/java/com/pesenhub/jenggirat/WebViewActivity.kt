package com.pesenhub.jenggirat

import android.annotation.SuppressLint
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
import com.pesenhub.jenggirat.databinding.ActivityWebviewBinding

/**
 * Portal WebView Order Online Laravel (Modul 10 PML - WebView).
 * Menampilkan halaman pemesanan web Laravel terintegrasi tanpa keluar dari aplikasi.
 */
class WebViewActivity : AppCompatActivity() {

    companion object {
        const val EXTRA_URL = "extra_url"
        const val EXTRA_TITLE = "extra_title"
    }

    lateinit var b: ActivityWebviewBinding
    lateinit var wbSet: WebSettings

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        b = ActivityWebviewBinding.inflate(layoutInflater)
        setContentView(b.root)

        ViewCompat.setOnApplyWindowInsetsListener(b.main) { v, insets ->
            val systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars())
            v.setPadding(systemBars.left, systemBars.top, systemBars.right, systemBars.bottom)
            insets
        }

        val title = intent.getStringExtra(EXTRA_TITLE) ?: "Order Online PesenHub"
        b.toolbarWebView.title = title
        b.toolbarWebView.setNavigationOnClickListener {
            if (b.webV.canGoBack()) {
                b.webV.goBack()
            } else {
                finish()
            }
        }

        webSettings()

        val targetUrl = intent.getStringExtra(EXTRA_URL)
            ?: MenuApiHelper.getBaseUrl(this)
        b.webV.loadUrl(targetUrl)
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun webSettings() {
        wbSet = b.webV.settings
        wbSet.domStorageEnabled = true
        wbSet.displayZoomControls = false
        wbSet.useWideViewPort = true
        wbSet.javaScriptEnabled = true
        wbSet.cacheMode = WebSettings.LOAD_DEFAULT
        wbSet.setGeolocationEnabled(true)
        wbSet.allowFileAccess = true
        wbSet.allowContentAccess = true
        wbSet.loadsImagesAutomatically = true

        b.webV.webViewClient = object : WebViewClient() {
            override fun onPageStarted(view: WebView?, url: String?, favicon: Bitmap?) {
                b.pbWebView.visibility = View.VISIBLE
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                b.pbWebView.visibility = View.GONE
            }
        }
    }

    override fun onKeyDown(keyCode: Int, event: KeyEvent?): Boolean {
        if (keyCode == KeyEvent.KEYCODE_BACK && b.webV.canGoBack()) {
            b.webV.goBack()
            return true
        }
        return super.onKeyDown(keyCode, event)
    }
}
