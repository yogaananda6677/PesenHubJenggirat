package com.pesenhub.jenggirat

import com.google.firebase.Timestamp
import com.google.firebase.firestore.FirebaseFirestore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException

/**
 * Helper Transaksi Pesanan berbasis Kotlin Coroutines (Modul 12 PML - Threads/Coroutine).
 * Menjalankan operasi insert, update, select (Firestore) dan arsip (SQLite) di Dispatchers.IO
 * menggunakan suspendCancellableCoroutine, async/await, dan Mutex agar Main/UI Thread bebas ANR.
 */
object OrderTransactionHelper {

    private val dbMutex = Mutex()

    suspend fun insertOrderToFirestore(
        dbFirestore: FirebaseFirestore,
        orderNumber: String,
        dataFirestore: Map<String, Any>
    ): Unit = withContext(Dispatchers.IO) {
        suspendCancellableCoroutine { cont ->
            dbFirestore.collection("orders").document(orderNumber)
                .set(dataFirestore)
                .addOnSuccessListener {
                    if (cont.isActive) cont.resume(Unit)
                }
                .addOnFailureListener { e ->
                    if (cont.isActive) cont.resumeWithException(e)
                }
        }
    }

    suspend fun fetchOrderById(
        dbFirestore: FirebaseFirestore,
        orderId: String
    ): Map<String, Any?>? = withContext(Dispatchers.IO) {
        suspendCancellableCoroutine { cont ->
            dbFirestore.collection("orders").document(orderId).get()
                .addOnSuccessListener { doc ->
                    if (cont.isActive) {
                        cont.resume(if (doc != null && doc.exists()) (doc.data ?: emptyMap()) else null)
                    }
                }
                .addOnFailureListener { e ->
                    if (cont.isActive) cont.resumeWithException(e)
                }
        }
    }

    suspend fun updateOrderFirestore(
        dbFirestore: FirebaseFirestore,
        docId: String,
        updateMap: Map<String, Any>
    ): Unit = withContext(Dispatchers.IO) {
        suspendCancellableCoroutine { cont ->
            dbFirestore.collection("orders").document(docId)
                .update(updateMap)
                .addOnSuccessListener {
                    if (cont.isActive) cont.resume(Unit)
                }
                .addOnFailureListener { e ->
                    if (cont.isActive) cont.resumeWithException(e)
                }
        }
    }

    suspend fun archiveOrderToSqlite(
        dbHelper: DBOpenHelper,
        idPesanan: String,
        namaPelanggan: String,
        hpPelangganRaw: String,
        detailItem: String,
        metodeBayar: String,
        totalBayar: Long
    ): Unit = withContext(Dispatchers.IO) {
        dbMutex.withLock {
            val hpDecrypted = AesCryptoHelper.decryptIfEncrypted(hpPelangganRaw)
            val hpEncrypted = AesCryptoHelper.encrypt(hpDecrypted)
            val waktuSelesai = SimpleDateFormat("dd/MM/yyyy HH:mm", Locale.getDefault()).format(Date())
            val sqlInsert = "insert or replace into riwayat_transaksi(" +
                "id_pesanan, nama_pelanggan, hp_pelanggan, detail_item, metode_bayar, total_bayar, status_order, waktu_selesai) " +
                "values (?, ?, ?, ?, ?, ?, ?, ?)"
            dbHelper.writableDatabase.execSQL(
                sqlInsert,
                arrayOf(idPesanan, namaPelanggan, hpEncrypted, detailItem, metodeBayar, totalBayar, "COMPLETED", waktuSelesai)
            )
        }
    }

    /**
     * Menyelesaikan pesanan secara paralel (async/await) ke Cloud Firestore dan SQLite Lokal.
     */
    suspend fun completeOrderAndArchive(
        dbFirestore: FirebaseFirestore,
        dbHelper: DBOpenHelper,
        docId: String,
        orderNumber: String,
        namaPelanggan: String,
        hpPelangganRaw: String,
        detailItem: String,
        metodeBayar: String,
        totalBayar: Long
    ) = coroutineScope {
        val updateMap = mapOf<String, Any>(
            "status" to "COMPLETED",
            "updatedAt" to Timestamp.now()
        )
        val firestoreDeferred = async(Dispatchers.IO) {
            updateOrderFirestore(dbFirestore, docId, updateMap)
        }
        val sqliteDeferred = async(Dispatchers.IO) {
            archiveOrderToSqlite(
                dbHelper = dbHelper,
                idPesanan = orderNumber,
                namaPelanggan = namaPelanggan,
                hpPelangganRaw = hpPelangganRaw,
                detailItem = detailItem,
                metodeBayar = metodeBayar,
                totalBayar = totalBayar
            )
        }
        firestoreDeferred.await()
        sqliteDeferred.await()
    }
}
