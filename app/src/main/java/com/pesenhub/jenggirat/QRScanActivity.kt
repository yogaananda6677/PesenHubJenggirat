package com.pesenhub.jenggirat

import android.content.pm.PackageManager
import android.os.Bundle
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.lifecycleScope
import com.google.firebase.firestore.FirebaseFirestore
import kotlinx.coroutines.launch
import com.journeyapps.barcodescanner.BarcodeCallback
import com.journeyapps.barcodescanner.BarcodeResult
import com.pesenhub.jenggirat.databinding.ActivityQrScanBinding
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class QRScanActivity : AppCompatActivity() {

    lateinit var b: ActivityQrScanBinding
    lateinit var dbFirestore: FirebaseFirestore
    lateinit var dbHelper: DBOpenHelper

    private var scannedOrderId: String? = null
    private var dataOrderDitemukan: Map<String, Any?>? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        b = ActivityQrScanBinding.inflate(layoutInflater)
        setContentView(b.root)

        dbFirestore = FirebaseFirestore.getInstance()
        dbHelper = DBOpenHelper(this)

        // Cek izin Kamera
        if (ContextCompat.checkSelfPermission(this, android.Manifest.permission.CAMERA)
            != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, arrayOf(android.Manifest.permission.CAMERA), 101)
        }

        // Mulai scanning QR Code (Bab 10 Modul PM Pak Benni)
        b.barcodeScannerView.decodeSingle(object : BarcodeCallback {
            override fun barcodeResult(result: BarcodeResult?) {
                if (result != null && result.text.isNotEmpty()) {
                    prosesHasilScan(result.text.trim())
                }
            }
        })

        b.btnVerifikasiSelesai.setOnClickListener {
            selesaikanPesananDanArsipkan()
        }

        b.btnScanUlang.setOnClickListener {
            resetScanner()
        }
    }

    private fun prosesHasilScan(orderId: String) {
        scannedOrderId = orderId
        b.barcodeScannerView.pause()

        Toast.makeText(this, "QR Terbaca: $orderId, mencari data...", Toast.LENGTH_SHORT).show()

        // Cari dokumen pesanan di Firestore menggunakan Coroutine (Dispatchers.IO)
        lifecycleScope.launch {
            try {
                val data = OrderTransactionHelper.fetchOrderById(dbFirestore, orderId)
                if (data != null) {
                    dataOrderDitemukan = data

                    val noOrder = data["orderNumber"] ?: orderId
                    val nama = data["customerName"] ?: "-"
                    val item = data["menuItem"] ?: "-"
                    val status = data["status"] ?: "PENDING"

                    b.txHasilOrderNumber.text = "No. Pesanan: #$noOrder"
                    b.txHasilCustomer.text = "Pelanggan: $nama"
                    b.txHasilItem.text = "Item: $item"
                    b.txHasilStatus.text = "Status: $status"

                    b.layoutHasilScan.visibility = View.VISIBLE
                } else {
                    Toast.makeText(this@QRScanActivity, "Pesanan #$orderId tidak ditemukan di server!", Toast.LENGTH_LONG).show()
                    resetScanner()
                }
            } catch (e: Exception) {
                Toast.makeText(this@QRScanActivity, "Gagal mengambil data pesanan: ${e.message}", Toast.LENGTH_SHORT).show()
                resetScanner()
            }
        }
    }

    private fun selesaikanPesananDanArsipkan() {
        val orderId = scannedOrderId ?: return
        val order = dataOrderDitemukan ?: return

        val nama = order["customerName"]?.toString() ?: "-"
        val hp = order["customerPhone"]?.toString() ?: "-"
        val menu = order["menuItem"]?.toString() ?: "-"
        val metode = order["paymentMethod"]?.toString() ?: "Tunai"
        val total = (order["total"] as? Number)?.toLong() ?: 0L

        // Update Firestore + Arsip SQLite paralel dengan Kotlin Coroutines (Modul 12 PML)
        lifecycleScope.launch {
            try {
                OrderTransactionHelper.completeOrderAndArchive(
                    dbFirestore = dbFirestore,
                    dbHelper = dbHelper,
                    docId = orderId,
                    orderNumber = orderId,
                    namaPelanggan = nama,
                    hpPelangganRaw = hp,
                    detailItem = menu,
                    metodeBayar = metode,
                    totalBayar = total
                )
                Toast.makeText(
                    this@QRScanActivity,
                    "Pesanan #$orderId berhasil diselesaikan dan diarsipkan ke SQLite!",
                    Toast.LENGTH_LONG
                ).show()
                finish()
            } catch (e: Exception) {
                Toast.makeText(this@QRScanActivity, "Gagal menyelesaikan pesanan: ${e.message}", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun resetScanner() {
        b.layoutHasilScan.visibility = View.GONE
        scannedOrderId = null
        dataOrderDitemukan = null
        b.barcodeScannerView.resume()
        b.barcodeScannerView.decodeSingle(object : BarcodeCallback {
            override fun barcodeResult(result: BarcodeResult?) {
                if (result != null && result.text.isNotEmpty()) {
                    prosesHasilScan(result.text.trim())
                }
            }
        })
    }

    override fun onResume() {
        super.onResume()
        b.barcodeScannerView.resume()
    }

    override fun onPause() {
        super.onPause()
        b.barcodeScannerView.pause()
    }
}
