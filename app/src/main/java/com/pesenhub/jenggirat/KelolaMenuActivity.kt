package com.pesenhub.jenggirat

import android.content.Intent
import android.os.Bundle
import android.view.View
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.widget.doAfterTextChanged
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import com.pesenhub.jenggirat.databinding.ActivityKelolaMenuBinding
import kotlinx.coroutines.launch

class KelolaMenuActivity : AppCompatActivity() {

    lateinit var b: ActivityKelolaMenuBinding

    private val listSemuaMenu = ArrayList<MenuKelolaModel>()
    private var kategoriTerpilih = "Semua"
    private var keywordCari = ""
    private var adapter: KelolaMenuAdapter? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        b = ActivityKelolaMenuBinding.inflate(layoutInflater)
        setContentView(b.root)

        b.toolbarKelolaMenu.setNavigationOnClickListener {
            finish()
        }

        // Setup RecyclerView
        b.rvKelolaMenu.layoutManager = LinearLayoutManager(this)
        adapter = KelolaMenuAdapter(
            context = this,
            listMenu = emptyList(),
            onToggleAvailable = { menu, isAvailable ->
                toggleKetersediaan(menu, isAvailable)
            },
            onEditClick = { menu ->
                val intent = Intent(this, FormMenuActivity::class.java).apply {
                    putExtra("IS_EDIT", true)
                    putExtra("SKU", menu.sku.ifEmpty { menu.id })
                    putExtra("NAMA", menu.name)
                    putExtra("KATEGORI", menu.category)
                    putExtra("DESKRIPSI", menu.description)
                    putExtra("HPP", menu.hppAmount)
                    putExtra("PRICE_OFFLINE", menu.priceForChannel("OFFLINE"))
                    putExtra("PRICE_WEB", menu.priceForChannel("CUSTOMER_WEB"))
                    putExtra("PRICE_GOFOOD", menu.priceForChannel("GOFOOD"))
                    putExtra("PRICE_GRABFOOD", menu.priceForChannel("GRABFOOD"))
                    putExtra("PRICE_SHOPEEFOOD", menu.priceForChannel("SHOPEEFOOD"))
                    putExtra("AVAILABLE", menu.available)
                }
                startActivity(intent)
            },
            onDeleteClick = { menu ->
                konfirmasiHapus(menu)
            }
        )
        b.rvKelolaMenu.adapter = adapter

        // Tombol Tambah Menu Header
        b.btnTambahMenuHeader.setOnClickListener {
            val intent = Intent(this, FormMenuActivity::class.java)
            startActivity(intent)
        }

        // Search Listener
        b.etSearchKelolaMenu.doAfterTextChanged { text ->
            keywordCari = text?.toString()?.trim() ?: ""
            filterDanTampilkan()
        }

        // Chips Kategori
        setupFilterChips()

        // Muat Data Master Menu dari Laravel MySQL (Coroutine)
        muatDataMySQL()
    }

    override fun onResume() {
        super.onResume()
        muatDataMySQL()
    }

    private fun setupFilterChips() {
        val chips = listOf(
            b.chipKatSemua to "Semua",
            b.chipKatMartabak to "Martabak Telur",
            b.chipKatTerangBulan to "Terang Bulan",
            b.chipKatMinuman to "Minuman"
        )

        chips.forEach { (view, kat) ->
            view.setOnClickListener {
                kategoriTerpilih = kat
                updateChipStyles(view, chips.map { it.first })
                filterDanTampilkan()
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
                v.setTextColor(android.graphics.Color.parseColor("#475569"))
            }
        }
    }

    private fun muatDataMySQL() {
        b.pbKelolaMenu.visibility = View.VISIBLE
        lifecycleScope.launch {
            try {
                val menus = MenuApiHelper.fetchMenus(this@KelolaMenuActivity)
                listSemuaMenu.clear()
                listSemuaMenu.addAll(menus)
                filterDanTampilkan()
            } catch (e: Exception) {
                Toast.makeText(
                    this@KelolaMenuActivity,
                    "Gagal memuat menu MySQL: ${e.message}",
                    Toast.LENGTH_SHORT
                ).show()
            } finally {
                b.pbKelolaMenu.visibility = View.GONE
            }
        }
    }

    private fun filterDanTampilkan() {
        var hasil = listSemuaMenu.toList()

        if (kategoriTerpilih != "Semua") {
            hasil = hasil.filter { it.category == kategoriTerpilih }
        }

        if (keywordCari.isNotEmpty()) {
            val kw = keywordCari.lowercase()
            hasil = hasil.filter {
                it.name.lowercase().contains(kw) ||
                it.sku.lowercase().contains(kw) ||
                it.description.lowercase().contains(kw)
            }
        }

        // Urutkan berdasarkan Kategori lalu Nama
        hasil = hasil.sortedWith(compareBy({ it.category }, { it.name }))

        adapter?.perbaruiData(hasil)

        if (hasil.isEmpty()) {
            b.layoutEmptyKelolaMenu.visibility = View.VISIBLE
            b.rvKelolaMenu.visibility = View.GONE
        } else {
            b.layoutEmptyKelolaMenu.visibility = View.GONE
            b.rvKelolaMenu.visibility = View.VISIBLE
        }
    }

    private fun toggleKetersediaan(menu: MenuKelolaModel, isAvailable: Boolean) {
        val sku = menu.sku.ifEmpty { menu.id }
        lifecycleScope.launch {
            try {
                val ok = MenuApiHelper.toggleAvailability(this@KelolaMenuActivity, sku, isAvailable)
                if (ok) {
                    val statusText = if (isAvailable) "Tersedia" else "Habis"
                    Toast.makeText(
                        this@KelolaMenuActivity,
                        "Status '${menu.name}' diubah ke: $statusText",
                        Toast.LENGTH_SHORT
                    ).show()
                    muatDataMySQL()
                } else {
                    Toast.makeText(this@KelolaMenuActivity, "Gagal mengubah status menu", Toast.LENGTH_SHORT).show()
                    filterDanTampilkan()
                }
            } catch (e: Exception) {
                Toast.makeText(this@KelolaMenuActivity, "Gagal mengubah status: ${e.message}", Toast.LENGTH_SHORT).show()
                filterDanTampilkan()
            }
        }
    }

    private fun konfirmasiHapus(menu: MenuKelolaModel) {
        AlertDialog.Builder(this)
            .setTitle("Hapus Menu")
            .setMessage("Yakin ingin menghapus menu '${menu.name}' (${menu.sku}) dari katalog MySQL?")
            .setPositiveButton("Hapus") { _, _ ->
                val sku = menu.sku.ifEmpty { menu.id }
                lifecycleScope.launch {
                    try {
                        val ok = MenuApiHelper.deleteMenu(this@KelolaMenuActivity, sku)
                        if (ok) {
                            Toast.makeText(
                                this@KelolaMenuActivity,
                                "Menu '${menu.name}' berhasil dihapus dari MySQL!",
                                Toast.LENGTH_SHORT
                            ).show()
                            muatDataMySQL()
                        } else {
                            Toast.makeText(this@KelolaMenuActivity, "Gagal menghapus menu", Toast.LENGTH_SHORT).show()
                        }
                    } catch (e: Exception) {
                        Toast.makeText(this@KelolaMenuActivity, "Gagal menghapus: ${e.message}", Toast.LENGTH_SHORT).show()
                    }
                }
            }
            .setNegativeButton("Batal", null)
            .show()
    }
}
