package com.pesenhub.jenggirat

import android.content.Intent
import android.graphics.Color
import android.os.Bundle
import android.view.View
import android.widget.TextView
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import com.google.firebase.auth.FirebaseAuth
import com.pesenhub.jenggirat.databinding.ActivityCustomerHomeBinding
import kotlinx.coroutines.launch

/**
 * Portal Pelanggan (Tanpa Login) sebagai halaman utama PesenHub Jenggirat.
 * Memuat katalog menu dari Laravel MySQL (Coroutine), WebView Order Online,
 * Gemini AI Best Seller Assistant, Peta & Rute OSMdroid, serta akses Portal Kasir (Login).
 */
class CustomerHomeActivity : AppCompatActivity(), View.OnClickListener {

    lateinit var b: ActivityCustomerHomeBinding
    private val listSemuaMenu = ArrayList<MenuKelolaModel>()
    private lateinit var adapter: CustomerMenuAdapter
    private var kategoriDipilih = "Semua"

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

        b.rvKatalogPelanggan.layoutManager = LinearLayoutManager(this)
        adapter = CustomerMenuAdapter(emptyList()) {
            // Klik menu -> buka Order Online (WebView)
            startActivity(Intent(this, WebViewActivity::class.java))
        }
        b.rvKatalogPelanggan.adapter = adapter

        listOf(
            b.btnPortalKasir,
            b.btnOrderWebView,
            b.btnAiBestSeller,
            b.btnLokasiOutlet
        ).forEach { it.setOnClickListener(this) }

        setupFilterChips()
        muatKatalogMySQL()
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
            R.id.btnOrderWebView -> {
                startActivity(Intent(this, WebViewActivity::class.java))
            }
            R.id.btnAiBestSeller -> {
                startActivity(Intent(this, GeminiAssistantActivity::class.java))
            }
            R.id.btnLokasiOutlet -> {
                startActivity(Intent(this, MapsActivity::class.java))
            }
        }
    }

    private fun setupFilterChips() {
        val chips = listOf(
            b.chipCustSemua to "Semua",
            b.chipCustMartabak to "Martabak Telur",
            b.chipCustTerangBulan to "Terang Bulan",
            b.chipCustMinuman to "Minuman"
        )
        chips.forEach { (view, kat) ->
            view.setOnClickListener {
                kategoriDipilih = kat
                updateChipStyles(view, chips.map { it.first })
                filterTampilkan()
            }
        }
    }

    private fun updateChipStyles(activeView: TextView, allViews: List<TextView>) {
        allViews.forEach { v ->
            if (v == activeView) {
                v.setBackgroundResource(R.drawable.bg_chip_active)
                v.setTextColor(getColor(R.color.white))
            } else {
                v.setBackgroundResource(R.drawable.bg_chip_inactive)
                v.setTextColor(Color.parseColor("#475569"))
            }
        }
    }

    private fun muatKatalogMySQL() {
        b.pbCustomerMenu.visibility = View.VISIBLE
        lifecycleScope.launch {
            listSemuaMenu.clear()
            try {
                val menus = MenuApiHelper.fetchMenus(this@CustomerHomeActivity, onlyAvailable = true)
                listSemuaMenu.addAll(menus)
            } catch (_: Exception) {
                // Fallback katalog otentik jika Laravel API offline
            }

            if (listSemuaMenu.isEmpty()) {
                listSemuaMenu.addAll(
                    listOf(
                        MenuKelolaModel("MTB-01", "MTB-01", "Martabak Daging Sapi Spesial", "Martabak Telur", "Isian daging sapi pilihan & telur bebek", 40000L),
                        MenuKelolaModel("MTB-02", "MTB-02", "Martabak Mozarella Mix 2", "Martabak Telur", "Lelehan keju mozarella premium", 55000L),
                        MenuKelolaModel("TBL-01", "TBL-01", "Terang Bulan Cut Pizza All In One", "Terang Bulan", "8 varian topping favorit dalam 1 loyang", 45000L),
                        MenuKelolaModel("TBL-02", "TBL-02", "Terang Bulan 2 Toping Besar", "Terang Bulan", "Coklat keju melimpah", 30000L),
                        MenuKelolaModel("MNM-01", "MNM-01", "Es Teh Manis Jumbo", "Minuman", "Segar pendamping martabak", 5000L)
                    )
                )
            }

            b.pbCustomerMenu.visibility = View.GONE
            filterTampilkan()
        }
    }

    private fun filterTampilkan() {
        val hasil = if (kategoriDipilih == "Semua") {
            listSemuaMenu
        } else {
            listSemuaMenu.filter { it.category == kategoriDipilih }
        }
        adapter.updateData(hasil)
    }
}
